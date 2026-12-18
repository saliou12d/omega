import sqlite3
from contextlib import closing

import pytest

from simulation.core.game_engine import GameEngine
from simulation.core.incident import briefing
from simulation.core.storage import Store
from simulation.preview import render, select_run


@pytest.mark.parametrize("handover", [True, False])
def test_response(tmp_path, handover):
    game = GameEngine(Store.create(tmp_path))
    with pytest.raises(ValueError):
        game.execute("blue correlate")
    game.execute("diagnose congestion")
    game.execute("configure qos syslog")
    assert "ESCALATION" not in game.execute("show timeline")
    assert "Two alerts" in render(game, "")
    if handover:
        game.execute("blue correlate")
        with pytest.raises(ValueError):
            game.execute("blue correlate")
    game.execute("red validate")
    game.execute("blue quarantine ws-07")
    with pytest.raises(ValueError):
        game.execute("blue correlate")
    game.execute("grc audit")
    assert game.state.completed
    assert game.state.player.morale == (91 if handover else 89)
    assert game.state.budget == (60 if handover else 65)
    restored = GameEngine(game.store)
    assert restored.execute("show timeline") == game.execute("show timeline")
    assert ("SKIPPED" in restored.execute("show journal")) != handover
    assert "MISSION JOURNAL" in render(restored, "")


def test_escalation(tmp_path):
    game = GameEngine(Store.create(tmp_path))
    game.execute("red validate")
    game.execute("grc audit")
    assert briefing(game.state)[0] == "Escalated"
    game.execute("configure qos syslog")
    assert briefing(game.state)[0] == "Two alerts"
    assert game.execute("show timeline").count("ESCALATION") == 1


def test_recover_previous_revision(tmp_path, monkeypatch):
    store = Store.create(tmp_path)
    game = GameEngine(store)
    game.execute("red validate")
    previous = game.state
    game.execute("configure qos syslog")
    with closing(sqlite3.connect(store.db)) as db, db:
        db.execute("UPDATE snapshots SET payload='{}' WHERE revision=2")
    store.slot("auto").write_bytes(b"bad")
    original = store.db.read_bytes()
    options = iter(["1", "r"])
    monkeypatch.setattr("builtins.input", lambda _: next(options))
    copy = select_run(tmp_path)
    assert copy.path != store.path and copy.read() == previous
    assert (
        store.db.read_bytes() == original and store.slot("auto").read_bytes() == b"bad"
    )


def test_recover_json(tmp_path):
    store = Store.create(tmp_path)
    game = GameEngine(store)
    game.execute("red validate")
    store.db.write_bytes(b"unreadable" * 100)
    copy, source = store.recover()
    assert source == "auto" and copy.read() == game.state
    store.slot("auto").write_bytes(b"bad")
    with pytest.raises(ValueError, match="No valid snapshot"):
        store.recover()


def test_reject_snapshot_jump(tmp_path):
    store = Store.create(tmp_path)
    old = store.read()
    with pytest.raises(ValueError):
        store.commit(old, old.model_copy(update={"revision": 4}))
    assert store.read() == old
