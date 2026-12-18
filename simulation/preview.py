"""Local single-player preview. Run with python -m simulation.preview."""

import argparse
import secrets
import webbrowser
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs

from . import world
from .core.game_engine import GameClock, GameEngine
from .core.incident import TRIAGE, briefing, investigated, journal, timeline
from .core.storage import Store
from .divisions import blue_team, joint, red_team
from .main import ERRORS, ROOT
from .network import PACKETS, VLANS, trace

STYLE = Path(__file__).with_name("preview.css").read_text(encoding="utf-8")


def button(command, label):
    return f'<button name="cmd" value="{escape(command)}">{label}</button>'


def objective(s):
    if s.completed:
        return (
            "DEBRIEF",
            "Incident closed",
            joint.coverage(s)
            if joint.assess(s).sealed
            else "Logs are flowing and WS-07 is isolated. Review the timeline before leaving your shift.",
            [("show timeline", "Review timeline")],
        )
    if not s.qos and not any(e.action == "diagnose congestion" for e in s.history):
        return (
            "M01 / NETWORK FAILURE",
            "Find the missing log",
            "Chen: “APP-01 sent a log. The SOC never received it. Inspect #0004 and the queue. Where did the packet stop?”",
            [
                ("diagnose acl", "ACL-120 denied it"),
                ("diagnose congestion", "R-01 ran out of queue space"),
                ("diagnose link", "APP-01 is offline"),
            ],
        )
    if not s.qos:
        return (
            "M02 / MISSING TELEMETRY",
            "Restore Syslog",
            "Reserve five slots for priority logs. Watch the route to SIEM-01 and verify packet #0004.",
            [("configure qos syslog", "Reserve priority slots · 20 cr")],
        )
    if red_team.plan(s) and not s.validated:
        count = len(blue_team.evidence(s))
        return (
            "M04 / AUTHORIZED EXERCISE",
            "Seal the assessment",
            f"HQ-04 covers two simulated denies. {count}/2 alerts filed. Collect missing evidence below before sealing or accept gaps in the report.",
            [
                (red_team.RUN, "Run exercise · 5 cr"),
                ("show exercise", "Review authorization"),
            ],
        )
    if not s.quarantined and not investigated(s):
        return (
            "M03 / SUSPICIOUS ACTIVITY",
            "Contain WS-07" if s.validated else "Investigate the backlog",
            "Two blocked requests surfaced. Spend 15 minutes comparing their sources and arrange a spare desk, or isolate without a handover.",
            [
                (TRIAGE, "Investigate + handover · 5 cr"),
                ("blue quarantine ws-07", "Isolate now · 10 cr / −2 morale")
                if s.validated
                else ("red validate", "Quick validation · 5 cr"),
            ],
        )
    if not s.validated:
        return (
            "M03–04 / BOUNDARY CHECK",
            "Verify the denies",
            "Compare #0003 and #0005 with the ACL list. Seal both results before disconnecting WS-07.",
            [
                ("red plan database", "Plan exercise · database first"),
                ("red plan dns", "Plan exercise · DNS first"),
                ("red validate", "Quick validation · 5 cr"),
            ],
        )
    if not s.quarantined:
        return (
            "RESPONSE / BLUE TEAM",
            "Contain WS-07",
            "The evidence is safe. Staff can keep working at the spare desk.",
            [("blue quarantine ws-07", "Isolate WS-07 · 10 cr")],
        )
    if joint.assess(s).opened:
        location, brief = joint.guidance(s)
        choices = [(a, joint.label(a)) for a in joint.options(s)]
        return (
            "HQ-05 / JOINT REVIEW",
            location,
            brief,
            choices or [("grc audit", "Submit joint audit")],
        )
    return (
        "M05 / EMERGENCY AUDIT",
        "Brief the commander",
        "Check the findings. Close the incident once monitoring, containment and evidence are confirmed.",
        [
            (joint.REVIEW, "Open joint review · HQ-05"),
            ("show findings", "Inspect findings"),
            ("grc audit", "Standard audit · close incident"),
        ],
    )


def topology(s):
    positions = {
        "WS-07": (90, 60),
        "APP-01": (90, 190),
        "DB-01": (565, 42),
        "SIEM-01": (565, 125),
        "DNS-EXT-01": (565, 208),
        "R-01": (325, 125),
    }
    links = []
    nodes = []
    for name, (x, y) in positions.items():
        isolated = name == "WS-07" and s.quarantined
        color = (
            "#728798"
            if isolated
            else "#3ce5b5"
            if name == "SIEM-01" and s.qos
            else "#ffc161"
            if name in ("R-01", "SIEM-01")
            else "#72c8ff"
        )
        if name != "R-01":
            mid = 207 if x < 325 else 445
            links.append(
                f'<path d="M325 125 H{mid} V{y} H{x}" stroke="{color}" stroke-width="2" fill="none" stroke-dasharray="{"4 6" if isolated or (name == "SIEM-01" and not s.qos) else "none"}"/>'
            )
        sub = (
            "ISOLATED"
            if isolated
            else "CONGESTED"
            if name == "R-01"
            else "EXTERNAL"
            if name == "DNS-EXT-01"
            else f"VLAN {VLANS[name]}"
        )
        nodes.append(
            f'<g transform="translate({x},{y})"><rect x="-73" y="-26" width="146" height="52" rx="7" stroke="{color}" fill="#101e2b"/><circle cx="-56" cy="-6" r="4" fill="{color}"/><text y="-3">{name}</text><text y="15" style="fill:{color};font-size:11px">{sub}</text></g>'
        )
    return (
        '<svg viewBox="0 0 655 250" aria-label="Headquarters network diagram">'
        + "".join(links + nodes)
        + "</svg>"
    )


def desks(s):
    saved = blue_team.evidence(s)
    if not s.qos:
        return ""
    rows = []
    for cmd, key in blue_team.CAPTURES.items():
        p = PACKETS[key]
        control = (
            button(cmd, "File evidence")
            if key not in saved and not s.quarantined
            else ("Filed" if key in saved else "Expired")
        )
        rows.append(
            f'<div class="case"><b>{blue_team.PRIORITIES[key]} · #{key}</b><span>{p.src} → {p.dst}</span>{control}</div>'
        )
    planning = ""
    if not s.validated and not red_team.plan(s):
        planning = button("red plan database", "Database first") + button(
            "red plan dns", "DNS first"
        )
    return f"""<div class="grid desks">
    <section><h3>BLUE TEAM / SOC INBOX &nbsp; {len(saved)}/2 FILED</h3>
    <p><b>{blue_team.response(s)}</b> · File P1 within 15 minutes of recovery. Each filing takes one turn. Unfiled alerts expire at isolation.</p>
    {"".join(rows)}{button("show alerts", "Inspect alerts")}{button("show evidence", "Case file")}</section>
    <section><h3>RED TEAM / CONTROL VALIDATION</h3>
    <p>{escape(red_team.report(s))}</p>{planning}{button("show exercise", "View report")}</section></div>"""


def render(engine, output, city_path=""):
    s = engine.state
    heading, notice = briefing(s)
    tasks = "".join(
        f'<li class="{status}"><small>{key} · {status.upper()}</small>{label}</li>'
        for key, label, status in journal(s)
    )
    feed = escape("\n".join(reversed(timeline(s))))
    stage, title, brief, options = objective(s)
    cards = ""
    for key, p in PACKETS.items():
        status = trace(s, key).status
        cards += button(
            "show packet " + key,
            f'<span>#{key}</span><b>{p.service}</b><small>{p.src} → {p.dst}</small><strong class="{status}">{status}</strong>',
        )
    tools = "".join(
        button("show " + name, name)
        for name in (
            "queueing",
            "access-lists",
            "interfaces",
            "baseline",
            "history",
            "coverage",
            "risks",
        )
    )
    choices = "".join(button(*item) for item in options)
    fields = f'<input type="hidden" name="rev" value="{s.revision}">'
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>The Silent Breach · Aegis Omega</title><style>{STYLE}</style>
<header><b>◈ &nbsp; AEGIS<span> / </span>OMEGA</b><a href="{city_path}" style="color:#65e8c1">Explore Port Meridian ↗</a><strong class="{s.alert}">● {s.alert} ALERT</strong></header>
<main><div class="summary"><h1>The Silent Breach</h1><div>TURN {s.turn:02} · {GameClock.display(s)} &nbsp; | &nbsp; Budget <b>{s.budget}</b> &nbsp; Morale <b>{s.player.morale}%</b> &nbsp; GRC <b>{s.compliance}</b></div></div>
<form method="post">{fields}
<div class="dispatch"><b>{heading}</b><span>{notice}</span>{button("save", "Save checkpoint")}</div>
<div class="grid"><section><h3>01 &nbsp; / &nbsp; LIVE TOPOLOGY</h3>{topology(s)}<div class="packets">{cards}</div></section>
<aside><h3>{stage}</h3><h2>{title}</h2><p>{brief}</p>{choices}</aside></div>
{desks(s)}
<section class="terminal"><nav><h3>R-01 &nbsp; / &nbsp; SIMULATED CLI</h3>{tools}</nav><pre>{escape(output)}</pre></section></form>
<form method="post" class="prompt">{fields}<label for="command">OPS &gt;</label><input id="command" name="cmd" maxlength="64" required autocomplete="off" placeholder="Type help for fictional commands"><button>Run ↵</button></form>
<section class="log"><h3>MISSION JOURNAL</h3><ol>{tasks}</ol>
<details><summary>Incident timeline · latest first</summary><pre>{feed}</pre></details></section>
<footer>TRAINING SIMULATION · Fictional syntax, not Cisco IOS &nbsp; / &nbsp; {escape(engine.store.path.name)} · SQLite revision {s.revision}</footer></main></html>"""


class Preview(HTTPServer):
    def __init__(self, engine):
        super().__init__(("127.0.0.1", 0), Handler)
        self.engine = engine
        self.message = ""
        self.output = "08:00   SOC / SIEM-01 missing APP-01 logs. Select a packet to inspect its path."
        self.route = "/" + secrets.token_urlsafe(24)
        self.origin = f"http://127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    timeout = 4

    def log_message(self, *args):
        pass

    def valid(self):
        return (
            self.path in (self.server.route, self.server.route + "/city")
            and self.headers.get("Host") == self.server.origin[7:]
        )

    def do_GET(self):
        if not self.valid():
            return self.send_error(404)
        nonce = secrets.token_urlsafe(24)
        if self.path.endswith("/city"):
            body = world.view(
                self.server.engine, self.server.route, nonce, self.server.message
            ).encode()
        else:
            body = render(
                self.server.engine, self.server.output, self.server.route + "/city"
            ).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header(
            "Content-Security-Policy",
            f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'",
        )
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if not self.valid() or self.headers.get("Origin") != self.server.origin:
            return self.send_error(403)
        engine = self.server.engine
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 512:
                return self.send_error(400)
            data = parse_qs(
                self.rfile.read(length).decode(), strict_parsing=True, max_num_fields=2
            )
            if self.path.endswith("/city"):
                version = int(data["version"][0])
                action = data["action"][0]
                try:
                    if action.startswith("ops "):
                        self.server.message = world.operate(engine, action, version)
                    else:
                        _, self.server.message = world.field(
                            engine.store, action, version
                        )
                except ERRORS as error:
                    self.server.message = str(error)
                self.send_response(303)
                self.send_header("Location", self.path)
                self.end_headers()
                return
            cmd = " ".join(data["cmd"][0].lower().split())
            rev = int(data["rev"][0])
        except (ValueError, KeyError):
            return self.send_error(400)
        try:
            if rev != engine.state.revision:
                raise ValueError(
                    "Stale view. Review the current network before retrying."
                )
            if cmd == "help":
                from .core.game_engine import ACTIONS, DIAGNOSTICS

                result = " · ".join([*DIAGNOSTICS, *ACTIONS, "save"])
            elif cmd == "save":
                engine.store.save(engine.state, "manual")
                result = "Manual checkpoint saved."
            elif cmd == "diagnose link":
                result = "Check show interfaces. Is APP-01 up?"
            elif cmd == "diagnose acl":
                result = "Check show access-lists. Which rule matches UDP/514?"
            else:
                result = engine.execute(cmd, expected_revision=rev)
            self.server.output = f"> {cmd}\n{result}"
        except ERRORS as error:
            self.server.output = str(error)
            if engine.state.revision != rev and isinstance(error, OSError):
                self.server.output += " | SQLite committed. Autosave failed."
        self.send_response(303)
        self.send_header("Location", self.server.route)
        self.end_headers()


def select_run(root):
    runs = sorted(
        (
            p
            for p in root.glob("run-*")
            if p.is_dir()
            and not p.is_symlink()
            and p.resolve().parent == root.resolve()
        ),
        key=lambda p: p.stat().st_mtime_ns,
        reverse=True,
    )
    if not runs:
        raise ValueError("No saved campaigns. Start a new game.")
    for i, path in enumerate(runs, 1):
        try:
            s = Store(path).read()
            label = f"Turn {s.turn} | {briefing(s)[0]} | {s.budget} credits"
        except ERRORS:
            label = "Unreadable database | try recovery"
        print(f"{i}. {path.name} | {label}")
    index = int(input("Run number > "))
    if not 1 <= index <= len(runs):
        raise ValueError("Invalid run")
    store = Store(runs[index - 1])
    mode = (
        input(
            "Enter resumes, M copies manual checkpoint, R recovers newest valid snapshot > "
        )
        .strip()
        .lower()
    )
    if mode == "r":
        branch, source = store.recover()
        print(
            f"Recovered {source} revision {branch.read().revision} into {branch.path.name}"
        )
        return branch
    if mode == "m":
        return Store.create(root, store.load("manual"))
    if mode:
        raise ValueError("Unknown selection")
    return store


def practice_run(root):
    """Create an independent checkpoint through normal, replayable actions."""
    engine = GameEngine(Store.create(root))
    for action in (
        "diagnose congestion",
        "configure qos syslog",
        "blue collect 0003",
        "red plan database",
        "red exercise",
        "blue quarantine ws-07",
        "purple review",
    ):
        engine.execute(action)
    return engine.store


def main():
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument(
        "--drill",
        action="store_true",
        help="New practice run at the HQ-05 recovery decision",
    )
    modes.add_argument("--choose", action="store_true")
    modes.add_argument(
        "--resume", action="store_true", help="Continue most recently updated run"
    )
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    if args.drill:
        store = practice_run(ROOT)
    elif args.choose:
        try:
            store = select_run(ROOT)
        except ERRORS as error:
            parser.error(str(error))
    elif args.resume:
        latest = max(
            (
                p
                for p in ROOT.glob("run-*/campaign.sqlite")
                if not p.parent.is_symlink()
            ),
            key=lambda p: p.stat().st_mtime_ns,
            default=None,
        )
        if latest is None:
            parser.error("No saved run. Launch without --resume.")
        store = Store(latest.parent)
    else:
        store = Store.create(ROOT)
    try:
        engine = GameEngine(store)
    except ERRORS as error:
        parser.error(f"{error}. Use --choose and select recovery.")
    with Preview(engine) as server:
        if args.resume or args.choose:
            server.output = server.engine.execute("show timeline")
        if args.drill:
            server.output = "HQ-05 practice · WS-07 contained. One of two alerts filed. Choose a recovery method."
        url = server.origin + server.route + ("" if args.drill else "/city")
        print(f"Open {url}  |  Ctrl+C ends preview", flush=True)
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
