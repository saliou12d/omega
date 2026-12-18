import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile, mkdtemp

from .game_engine import replay
from .models import GameState


def decode(raw):
    state = GameState.model_validate_json(raw)
    if state != replay(state.seed, state.history) or set(state.model_fields_set) != set(
        GameState.model_fields
    ):
        raise ValueError("Snapshot does not match campaign history")
    return state


class Store:
    def __init__(self, path):
        self.path = Path(path)
        self.db = self.path / "campaign.sqlite"
        if self.path.is_symlink() or self.db.is_symlink():
            raise ValueError("Invalid campaign path")

    @classmethod
    def create(cls, root, state=None):
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        s = state or GameState()
        decode(s.model_dump_json())
        store = cls(mkdtemp(prefix="run-", dir=root))
        with closing(sqlite3.connect(store.db)) as db, db:
            db.execute(
                "CREATE TABLE snapshots(revision INTEGER PRIMARY KEY, payload TEXT NOT NULL)"
            )
            db.execute(
                "INSERT INTO snapshots VALUES (?,?)", (s.revision, s.model_dump_json())
            )
        store.save(s, "auto")
        return store

    def read(self):
        if not self.db.is_file():
            raise ValueError("Campaign missing")
        with closing(sqlite3.connect(self.db)) as db:
            row = db.execute(
                "SELECT revision,payload FROM snapshots ORDER BY revision DESC LIMIT 1"
            ).fetchone()
            if not row:
                raise ValueError("Empty campaign")
            state = decode(row[1])
            if row[0] != state.revision:
                raise ValueError("Revision mismatch")
            return state

    def commit(self, old, new):
        if (
            new.revision != old.revision + 1
            or new.seed != old.seed
            or new.history[:-1] != old.history
        ):
            raise ValueError("Invalid snapshot transition")
        payload = new.model_dump_json()
        decode(payload)
        with closing(sqlite3.connect(self.db)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT revision,payload FROM snapshots ORDER BY revision DESC LIMIT 1"
            ).fetchone()
            if not row or row[0] != old.revision or decode(row[1]) != old:
                raise ValueError("Campaign changed. Reopen with Continue.")
            db.execute(
                "INSERT INTO snapshots VALUES (?,?)",
                (new.revision, payload),
            )

    def recover(self):
        """Branch from the most recent replayable snapshot without editing the source."""
        candidates = []
        if self.db.is_file():
            try:
                with closing(
                    sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)
                ) as db:
                    for revision, raw in db.execute(
                        "SELECT revision,payload FROM snapshots ORDER BY revision DESC"
                    ):
                        try:
                            state = decode(raw)
                        except ValueError:
                            continue
                        if state.revision == revision:
                            candidates.append((state, "SQLite"))
                            break
            except sqlite3.DatabaseError:
                pass
        for slot in ("auto", "manual"):
            try:
                candidates.append((self.load(slot), slot))
            except (OSError, ValueError):
                continue
        if not candidates:
            raise ValueError("No valid snapshot. Original files preserved.")
        state, source = max(candidates, key=lambda entry: entry[0].revision)
        return Store.create(self.path.parent, state), source

    def slot(self, name):
        if name not in ("manual", "auto"):
            raise ValueError("Invalid slot")
        path = self.path / (name + ".json")
        if path.is_symlink():
            raise ValueError("Invalid slot path")
        return path

    def load(self, name):
        return decode(self.slot(name).read_bytes())

    def save(self, state, name):
        path = self.slot(name)
        raw = state.model_dump_json(indent=2)
        decode(raw)
        if path.exists():
            try:
                self.load(name)
            except ValueError:
                with NamedTemporaryFile(
                    dir=self.path, prefix=name + "-damaged-", delete=False
                ) as backup:
                    backup.write(path.read_bytes())
        with NamedTemporaryFile(dir=self.path, delete=False) as tmp:
            tmp.write(raw.encode())
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp.name, path)
