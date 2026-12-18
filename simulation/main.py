import sqlite3
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .core.game_engine import ACTIONS, DIAGNOSTICS, GameClock, GameEngine
from .core.storage import Store

console = Console(markup=False)
ROOT = Path(__file__).resolve().parents[1] / "saves"
ERRORS = (ValueError, OSError, sqlite3.Error)


def guide():
    table = Table(
        title="Training simulator only | Fictional syntax, not Cisco IOS",
        border_style="cyan",
    )
    table.add_column("Command")
    table.add_column("Purpose")
    for action, (division, cost, desc) in ACTIONS.items():
        table.add_row(action, f"{division} / {cost} credits / {desc}")
    table.add_row("Diagnostics", " | ".join(DIAGNOSTICS))
    table.add_row("save / menu / help", "Manual snapshot / return / command list")
    console.print(table)


def play(engine):
    console.print(
        Panel(
            "THE SILENT BREACH   /   001\nTwo denied flows. A missing log. Prove what happened, contain WS-07 and restore monitoring before closing the audit.",
            border_style="cyan",
        )
    )
    console.print(engine.execute("show packets"))
    guide()
    while True:
        s = engine.state
        console.print(
            f"Turn {s.turn}  {GameClock.display(s)}  {s.alert}  Budget {s.budget}  Morale {s.player.morale}  GRC {s.compliance}",
            style="bold cyan",
        )
        if s.completed:
            console.print(
                "MISSION COMPLETE | show history for debrief / menu to leave",
                style="green",
            )
        action = console.input("OPS > ").strip().lower()
        try:
            if action == "menu":
                return
            if action == "help":
                guide()
            elif action == "save":
                engine.store.save(s, "manual")
                console.print("Manual save written.")
            else:
                console.print(engine.execute(action))
        except ERRORS as error:
            console.print(str(error), style="yellow")
            if engine.state != s:
                console.print(
                    "SQLite committed. Autosave failed. Continue resumes SQLite.",
                    style="red",
                )


def resume():
    runs = sorted(
        (p for p in ROOT.glob("run-*") if p.is_dir() and not p.is_symlink()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    if not runs:
        console.print("No campaigns yet.")
        return None
    for i, p in enumerate(runs, 1):
        console.print(f"{i}  {p.name}")
    index = int(console.input("Campaign number > "))
    if not 1 <= index <= len(runs):
        raise ValueError("Unknown campaign")
    store = Store(runs[index - 1])
    slot = console.input(
        "Enter for latest SQLite state, or manual / auto to restore a copy > "
    ).strip()
    if slot:
        return Store.create(ROOT, store.load(slot))
    return store


def main():
    while True:
        console.print(
            Panel(
                "AEGIS-OMEGA OPS   /   DETECT. INVESTIGATE. ENGINEER. GOVERN.\n1 New Game     2 Continue     3 Help     4 Exit",
                border_style="cyan",
            )
        )
        choice = console.input("> ").strip().lower()
        try:
            if choice in ("4", "exit"):
                return
            if choice in ("3", "help"):
                guide()
            elif choice in ("1", "new game"):
                play(GameEngine(Store.create(ROOT)))
            elif choice in ("2", "continue") and (store := resume()):
                play(GameEngine(store))
        except ERRORS as error:
            console.print(f"Unable to open campaign: {error}", style="red")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        pass
