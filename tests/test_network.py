import pytest

from simulation.core.game_engine import GameEngine
from simulation.core.storage import Store
from simulation.network import PACKETS, Packet, Queue, inspect_packet


def test_policy_is_independent_of_packet_number(tmp_path):
    engine = GameEngine(Store.create(tmp_path))
    flow = Packet("APP-01", "SIEM-01", "UDP", "Other", 514)
    assert inspect_packet(engine.state, flow).status == "DROPPED"
    assert inspect_packet(engine.state, flow, Queue(load=0)).status == "PERMITTED"
    for field in ("protocol", "port", "src", "dst"):
        forged = flow._replace(
            **{
                field: {"protocol": "TCP", "port": 515, "src": "DB-01", "dst": "DB-01"}[
                    field
                ]
            }
        )
        assert inspect_packet(engine.state, forged).reason == "Implicit deny"


def test_cli(tmp_path):
    engine = GameEngine(Store.create(tmp_path))
    assert "ACL-120 permit" in engine.execute("  SHOW packet   0004 ")
    assert "DROPPED" in engine.execute("show queueing")
    with pytest.raises(ValueError):
        engine.execute("show packet 0009")
    engine.execute("configure qos syslog")
    assert "PERMITTED" in engine.execute("show packet 0004")
    assert "DROPPED" in engine.execute("show baseline")
    assert "PERMITTED" in engine.execute("show queueing")
    engine.execute("red validate")
    engine.execute("blue quarantine ws-07")
    assert "down" in engine.execute("show interfaces")
    assert "WS-07" not in engine.execute("show ip route")
    assert inspect_packet(engine.state, PACKETS["0003"]).status == "ISOLATED"
    assert GameEngine(engine.store).execute("show packets") == engine.execute(
        "show packets"
    )
