import pytest

from simulation.core.game_engine import GameEngine
from simulation.core.storage import Store
from simulation.preview import render


@pytest.fixture
def game(tmp_path):
    return GameEngine(Store.create(tmp_path))


def test_scope_and_permissions(game):
    assert "offline" in game.execute("show alerts")
    for action in (
        "blue collect 0003",
        "red exercise",
        "red plan dns",
        "red plan outside",
        "blue collect 0004",
    ):
        with pytest.raises(ValueError):
            game.execute(action)
    assert game.state.revision == 0
    game.execute("configure qos syslog")
    game.execute("red plan dns")
    before = game.state
    for action in ("red plan database", "red validate", "red exercise outside"):
        with pytest.raises(ValueError):
            game.execute(action)
    assert game.store.read() == before == game.state


@pytest.mark.parametrize("first,second", [("database", "0005"), ("dns", "0003")])
def test_full_assessment(game, first, second):
    game.execute("configure qos syslog")
    assert "P1 #0003" in game.execute("show alerts")
    assert "SOC INBOX" in render(game, "")
    game.execute("blue collect 0003")
    with pytest.raises(ValueError):
        game.execute("blue collect 0003")
    game.execute(f"red plan {first}")
    game = GameEngine(game.store)
    assert "Seal the assessment" in render(game, "")
    game.execute("blue collect 0005")
    report = game.execute("red exercise")
    assert "Evidence 2/2" in report and report.rfind("#" + second) > report.find("#")
    assert "Detected 2/2" in report and "P1 on time" in report
    game.execute("blue quarantine ws-07")
    game.execute("grc audit")
    assert game.state.completed and game.state.budget == 65
    restored = GameEngine(game.store)
    assert restored.execute("show exercise") == report
    assert "ACL-110 Rule 20" in restored.execute("show evidence")
    assert restored.store.load("auto") == restored.state


def test_report_preserves_evidence_at_closure(game):
    game.execute("configure qos syslog")
    game.execute("red plan database")
    report = game.execute("red exercise")
    assert "Evidence 0/2" in report
    assert "Detected 2/2" in report and "P1 overdue" in report
    game.execute("blue collect 0005")
    assert game.execute("show exercise") == report
    game.execute("blue quarantine ws-07")
    assert "expired" in game.execute("show alerts")
    with pytest.raises(ValueError):
        game.execute("blue collect 0003")


def test_priority_clock_is_read_only(game):
    game.execute("configure qos syslog")
    assert "P1 due next turn" in game.execute("show alerts")
    assert "P1 due next turn" in game.execute("show alerts")
    game.execute("blue collect 0005")
    assert "P1 overdue" in game.execute("show alerts")
    game.execute("blue collect 0003")
    assert "P1 late" in GameEngine(game.store).execute("show alerts")
