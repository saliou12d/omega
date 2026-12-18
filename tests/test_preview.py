from http.client import HTTPConnection
from threading import Thread
from urllib.parse import urlencode

from simulation.core.game_engine import GameEngine
from simulation.core.storage import Store
from simulation.preview import Preview


def test_workstation(tmp_path):
    store = Store.create(tmp_path)
    game = GameEngine(store)
    with Preview(game) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()

        def request(action=None, origin=server.origin, rev=None):
            client = HTTPConnection("127.0.0.1", server.server_port, timeout=4)
            try:
                if action:
                    client.request(
                        "POST",
                        server.route,
                        urlencode(
                            {
                                "cmd": action,
                                "rev": game.state.revision if rev is None else rev,
                            }
                        ),
                        {"Origin": origin},
                    )
                else:
                    client.request("GET", server.route)
                response = client.getresponse()
                return response.status, response.read().decode()
            finally:
                client.close()

        try:
            assert "Find the missing log" in request()[1]
            assert request("red validate", "https://invalid.example")[0] == 403
            assert request("diagnose acl")[0] == 303
            assert "Which rule" in request()[1]
            assert game.state.revision == 0
            for action, expected in [
                ("show packet 0004", "ACL-120 permit"),
                ("diagnose congestion", "Restore Syslog"),
                ("configure qos syslog", "PERMITTED"),
                ("blue collect 0003", "1/2 FILED"),
                ("blue collect 0005", "2/2 FILED"),
                ("red plan database", "Seal the assessment"),
                ("red exercise", "Contain WS-07"),
                ("blue quarantine ws-07", "ISOLATED"),
                ("grc audit", "Incident closed"),
                ("save", "Manual checkpoint saved"),
            ]:
                assert request(action)[0] == 303
                assert expected in request()[1]
            request("grc audit", rev=0)
            assert "Stale view" in request()[1]
            assert game.state.completed and game.state.budget == 65
            assert GameEngine(store).state == game.state == store.load("manual")
        finally:
            server.shutdown()
            thread.join()
