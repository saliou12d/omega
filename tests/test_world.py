import json
import shutil
import subprocess
from http.client import HTTPConnection
from threading import Thread
from urllib.parse import urlencode

import pytest

from simulation.core.game_engine import GameEngine
from simulation.core.storage import Store
from simulation.preview import Preview
from simulation.world import LOCALS, OPERATORS, SITES, dialogue, field, view


def payload(engine):
    page = view(engine, "/test", "test", "")
    return json.JSONDecoder().raw_decode(page.split("const world=", 1)[1])[0]


def test_tour(tmp_path):
    store = Store.create(tmp_path)
    engine = GameEngine(store)
    w, _ = field(store)

    def act(cmd):
        nonlocal w
        w, _ = field(store, cmd, w["version"])

    with pytest.raises(ValueError):
        act("enter hq")
    for i in range(len(OPERATORS)):
        act(f"pick {i}")
        assert payload(engine)["operator"] == i
    with pytest.raises(ValueError, match="changed"):
        field(store, "enter hq", 0)
    for key, site in SITES.items():
        act("enter " + key)
        assert payload(engine)["task"][3]
        with pytest.raises(ValueError):
            act("answer 0")
        for i in range(len(LOCALS[key])):
            act(f"talk {i}")
        with pytest.raises(ValueError, match="try again"):
            act(f"answer {1 - site.answer}")
        act(f"answer {site.answer}")
        with pytest.raises(ValueError):
            act(f"answer {site.answer}")
        act("leave")
    restored = GameEngine(Store(store.path))
    data = payload(restored)
    assert len(data["met"]) == 12 and len(data["cleared"]) == 9
    assert restored.state.revision == 0
    before = dialogue("noc", 0, restored.state)
    restored.execute("configure qos syslog")
    assert dialogue("noc", 0, restored.state) != before
    assert field(store)[0] == w


@pytest.mark.skipif(
    not shutil.which("node"), reason="Optional browser logic harness requires Node"
)
def test_routes(tmp_path):
    engine = GameEngine(Store.create(tmp_path))

    def act(cmd):
        field(engine.store, cmd, field(engine.store)[0]["version"])

    scenes = [payload(engine)]
    for i in range(len(OPERATORS)):
        act(f"pick {i}")
        scenes.append(payload(engine))
    for key in SITES:
        act("enter " + key)
        scenes.append(payload(engine))
        act("leave")
    result = subprocess.run(
        ["node", "harness/city.cjs"],
        input=json.dumps(scenes),
        capture_output=True,
        check=False,
        encoding="utf-8",
        timeout=30,
    )
    assert result.returncode == 0, result.stderr


def test_city_http(tmp_path):
    with Preview(GameEngine(Store.create(tmp_path))) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def request(action=None, version=0, origin=server.origin):
            conn = HTTPConnection("127.0.0.1", server.server_port, timeout=4)
            try:
                conn.request(
                    "POST" if action else "GET",
                    server.route + "/city",
                    urlencode({"action": action, "version": version})
                    if action
                    else None,
                    {"Origin": origin},
                )
                response = conn.getresponse()
                return (
                    response.status,
                    response.read().decode(),
                    response.getheader("Content-Security-Policy"),
                )
            finally:
                conn.close()

        try:
            status, page, policy = request()
            assert status == 200 and "Port Meridian" in page
            assert page.split('script nonce="')[1].split('"')[0] in policy
            assert request("pick 1", origin="https://invalid.example")[0] == 403
            assert request("pick 1")[0] == 303
            request("enter noc", 1)
            request("talk 0", 2)
            assert "Engineer Chen" in request()[1]
            request("leave", 2)
            assert "City view changed" in request()[1]
            for cmd in (
                "configure qos syslog",
                "red validate",
                "blue quarantine ws-07",
            ):
                server.engine.execute(cmd)
            version = 3
            for site, cmd in (
                ("hq", "purple review"),
                ("data", "engineering restore local"),
                ("grc", "grc mitigate"),
                ("hq", "purple retest"),
                ("grc", "grc audit"),
            ):
                request("leave", version)
                request("enter " + site, version + 1)
                version += 2
                prev = server.engine.state.revision
                action = f"ops {prev} {cmd}"
                assert action in request()[1]
                assert request(action, version)[0] == 303
                assert server.engine.state.revision == prev + 1
            assert server.engine.state.completed
        finally:
            server.shutdown()
            thread.join()
