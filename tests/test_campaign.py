import pytest

from simulation import main
from simulation.core.game_engine import DIAGNOSTICS, CommandBus, GameEngine, replay
from simulation.core.models import Command, GameState, PlayerState
from simulation.core.storage import Store
from simulation.network import VLANS, neighbors, trace

RED = "red validate"
BLUE = "blue quarantine ws-07"
QOS = "configure qos syslog"
AUDIT = "grc audit"


@pytest.fixture
def game(tmp_path):
    return GameEngine(Store.create(tmp_path, GameState(seed=42)))


def test_reference(game):
    s = game.state
    assert (s.turn, s.alert, s.budget, s.compliance, s.player.morale) == (
        1,
        "YELLOW",
        100,
        78,
        85,
    )
    assert set(VLANS.values()) == {10, 20, 30, 40, "external"}
    assert trace(s, "0003") == ("BLOCKED", "ACL-110 Rule 20")
    assert trace(s, "0004") == ("DROPPED", "ACL-120 permit / R-01 congestion")
    assert trace(s, "0005") == ("BLOCKED", "ACL-130 Rule 10")


def test_diagnostics(game):
    before = game.state.model_dump_json()
    for key in DIAGNOSTICS:
        assert game.execute(key)
    assert game.state.model_dump_json() == before == game.store.read().model_dump_json()


def test_qos(game):
    game.execute(QOS)
    assert trace(game.state, "0004")[0] == "PERMITTED"
    assert game.state.budget == 80


def test_duplicate(game):
    game.execute(RED, command_id="a")
    before = game.state
    with pytest.raises(ValueError, match="Duplicate"):
        game.execute(QOS, command_id="a")
    with pytest.raises(ValueError, match="Already"):
        game.execute(RED)
    assert game.state == before == game.store.read()


def test_cost():
    with pytest.raises(ValueError, match="Insufficient"):
        CommandBus.apply(
            GameState(budget=19),
            Command(action=QOS, command_id="x", expected_revision=0),
        )


def test_audit(game):
    assert "Syslog" in game.execute(AUDIT)
    with pytest.raises(ValueError, match="unchanged"):
        game.execute(AUDIT)
    game.execute(QOS)
    assert "Syslog" not in game.execute(AUDIT)
    assert not game.state.completed
    game.execute(RED)
    game.execute(BLUE)
    game.execute(AUDIT)
    assert game.state.completed and game.state.compliance == 90


def test_quarantine(game):
    assert "WS-07" in neighbors(game.state)
    game.execute(RED)
    game.execute(BLUE)
    assert "WS-07" not in neighbors(game.state)
    assert trace(game.state, "0003")[0] == "ISOLATED"


def test_publication(game):
    seen = []

    def listener(event):
        assert game.store.read() == game.store.load("auto")
        seen.append(game.store.load("auto").history[-1])

    game.events.listeners.append(listener)
    game.execute(RED)
    assert tuple(seen) == game.state.history


def test_restore(game, tmp_path):
    game.execute(RED)
    saved = game.state
    game.store.save(saved, "manual")
    game.execute(BLUE)
    assert GameEngine(Store.create(tmp_path, game.store.load("manual"))).state == saved
    assert game.store.load("auto") == game.state == GameEngine(game.store).state


@pytest.mark.parametrize(
    "action,options",
    [
        ("show packets; dir", {}),
        (BLUE, {}),
        (RED, {"command_id": "../"}),
        (QOS, {"expected_revision": 1}),
    ],
)
def test_bad_command(game, action, options):
    before = game.state
    with pytest.raises(ValueError):
        game.execute(action, **options)
    assert game.state == before == game.store.read()


def test_role():
    with pytest.raises(ValueError, match="Unauthorized"):
        CommandBus.apply(
            GameState(player=PlayerState(role="observer")),
            Command(action=RED, command_id="x", expected_revision=0),
        )


@pytest.mark.parametrize(
    "raw", [b"{", b"{}", GameState(budget=999).model_dump_json().encode()]
)
def test_damage(game, raw):
    game.store.slot("auto").write_bytes(raw)
    with pytest.raises(ValueError):
        game.store.load("auto")
    assert game.store.read() == game.state
    game.execute(QOS)
    assert next(game.store.path.glob("auto-damaged-*")).read_bytes() == raw


def test_determinism(game, tmp_path):
    other = GameEngine(Store.create(tmp_path, GameState(seed=42)))
    for action in (RED, QOS, BLUE, AUDIT):
        game.execute(action)
        other.execute(action)
    assert game.state == other.state == replay(42, game.state.history)


def test_conflict(game):
    other = GameEngine(game.store)
    game.execute(QOS)
    with pytest.raises(ValueError, match="changed"):
        other.execute(RED)
    assert game.store.read() == game.state


def test_interruption(game, monkeypatch):
    def fail(*args):
        raise OSError("disk")

    monkeypatch.setattr("simulation.core.storage.os.replace", fail)
    old = game.state
    with pytest.raises(OSError):
        game.execute(QOS)
    assert game.store.load("auto") == old
    assert GameEngine(game.store).state.qos


def test_menu(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "ROOT", tmp_path)
    commands = iter(
        ["3", "1", RED, "save", "menu", "2", "1", "", BLUE, QOS, AUDIT, "menu", "4"]
    )
    monkeypatch.setattr(main.console, "input", lambda _: next(commands))
    main.main()
    store = Store(next(tmp_path.iterdir()))
    assert store.read().completed
    assert store.load("manual").revision == 1
