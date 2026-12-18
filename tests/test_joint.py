import pytest

from simulation import world
from simulation.core.game_engine import GameEngine
from simulation.core.storage import Store
from simulation.divisions import joint
from simulation.preview import practice_run, render


def test_practice_keeps_campaign(tmp_path):
    original = contained(tmp_path)
    drill = practice_run(tmp_path)
    assert drill.path != original.store.path
    assert original.store.read() == original.state
    assert drill.read() == drill.load("auto")
    assert joint.options(drill.read()) == (joint.LOCAL, joint.REPLICA)
    assert joint.assess(drill.read()).evidence == 1


def contained(tmp_path, documented=False):
    game = GameEngine(Store.create(tmp_path))
    game.execute("configure qos syslog")
    if documented:
        game.execute("blue collect 0003")
        game.execute("blue collect 0005")
    game.execute("red validate")
    game.execute("blue quarantine ws-07")
    return game


@pytest.mark.parametrize(
    "backup,decision,count,score,budget",
    [
        (joint.LOCAL, joint.TREAT, False, 92, 50),
        (joint.REPLICA, joint.ACCEPT, False, 88, 50),
        (joint.LOCAL, joint.ACCEPT, True, 92, 60),
        (joint.REPLICA, joint.TREAT, True, 96, 40),
    ],
)
def test_joint_review(tmp_path, backup, decision, count, score, budget):
    game = contained(tmp_path, count)
    for action in (joint.REVIEW, backup, decision, joint.RETEST, "grc audit"):
        assert action in render(game, "")
        game.execute(action)
        game = GameEngine(game.store)
    assert game.state.completed
    assert game.state.compliance == score and game.state.budget == budget
    assert game.store.load("auto") == game.state
    assert "Sealed" in game.execute("show coverage")
    assert "R-05" in game.execute("show journal")
    assert "HQ-05" in render(game, "")
    if backup == joint.LOCAL and decision == joint.ACCEPT:
        assert "RPO missed" in game.state.history[-1].report
        assert "unmet" in world.dialogue("grc", 0, game.state)


def test_guards(tmp_path):
    game = contained(tmp_path)
    game.execute(joint.REVIEW)
    game.execute(joint.LOCAL)
    before = game.state
    for blocked in (
        joint.REVIEW,
        joint.LOCAL,
        joint.REPLICA,
        joint.RETEST,
        joint.ACCEPT,
        "grc audit",
    ):
        with pytest.raises(ValueError):
            game.execute(blocked)
    assert game.store.read() == before
    assert "MISS" in game.execute("show risks")
    game.execute(joint.TREAT)
    assert "PASS" in game.execute("show risks")
    with pytest.raises(ValueError):
        game.execute(joint.ACCEPT)


def test_city_stations(tmp_path):
    game = contained(tmp_path)
    w, _ = world.field(game.store, "pick 1", 0)

    def move(action):
        nonlocal w
        w, _ = world.field(game.store, action, w["version"])

    for place, action in (
        ("hq", joint.REVIEW),
        ("data", joint.REPLICA),
        ("grc", joint.ACCEPT),
        ("hq", joint.RETEST),
        ("grc", "grc audit"),
    ):
        cmd = f"ops {game.state.revision} {action}"
        with pytest.raises(ValueError):
            world.operate(game, cmd, w["version"])
        move("enter " + place)
        assert cmd in world.view(game, "/test", "nonce", "")
        with pytest.raises(ValueError, match="Stale"):
            world.operate(game, "ops 0 " + action, w["version"])
        with pytest.raises(ValueError, match="City view"):
            world.operate(game, cmd, w["version"] - 1)
        world.operate(game, cmd, w["version"])
        move("leave")
    assert game.state.completed and game.state.compliance == 88
