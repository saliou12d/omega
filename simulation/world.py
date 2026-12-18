"""Persistent physical progression for the offline Port Meridian preview."""

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from html import escape
from pathlib import Path

from .core.incident import briefing, clock, investigated
from .divisions import joint
from .divisions.blue_team import evidence


@dataclass(frozen=True)
class Site:
    name: str
    sign: str
    color: str
    floors: int
    tool: str
    task: str
    options: tuple[str, str]
    answer: int


SITES = {
    "campus": Site(
        "Corporate Campus",
        "CAMPUS",
        "#9ce29b",
        3,
        "show interfaces",
        "An employee has left. What should the service desk do first?",
        ("Revoke active access", "Keep sessions open"),
        0,
    ),
    "soc": Site(
        "Security Operations Center",
        "SOC",
        "#73c8ff",
        2,
        "show alerts",
        "A database deny and a DNS deny arrived together. Which has P1 priority?",
        ("DNS #0005", "Database #0003"),
        1,
    ),
    "data": Site(
        "Data Center",
        "DATA",
        "#c5adff",
        2,
        "show queueing",
        "How do we establish a backup is usable?",
        ("Read its filename", "Test a restore in isolation"),
        1,
    ),
    "lab": Site(
        "Red Team Laboratory",
        "RED LAB",
        "#ff8880",
        2,
        "show exercise",
        "Which activity is covered by HQ-04?",
        ("The two synthetic deny checks", "Any system in the city"),
        0,
    ),
    "hq": Site(
        "Aegis Headquarters",
        "AEGIS",
        "#4fe6c3",
        4,
        "show journal",
        "Purple coordination needs proof of detection. What should we compare?",
        ("Building occupancy", "Exercise results and SOC evidence"),
        1,
    ),
    "noc": Site(
        "Network Operations Center",
        "NOC",
        "#ffc970",
        2,
        "show policy-map",
        "ACL-120 permits Syslog but R-01 drops it. What needs attention?",
        ("The congested queue", "The database deny rule"),
        0,
    ),
    "hospital": Site(
        "Meridian Hospital",
        "MEDICAL",
        "#ffafc4",
        3,
        "show timeline",
        "Which recovery objective sets the maximum acceptable outage?",
        ("RTO", "RPO"),
        0,
    ),
    "grc": Site(
        "Governance Offices",
        "GRC",
        "#aabaff",
        3,
        "show findings",
        "A control has an evidence gap. What belongs in the register?",
        ("Automatic closure", "An owner and treatment date"),
        1,
    ),
    "bank": Site(
        "Harbor Bank",
        "BANK",
        "#ffd983",
        2,
        "show evidence",
        "A transfer has an unresolved fraud flag. What is the next step?",
        ("Escalate for independent review", "Approve without review"),
        0,
    ),
}

# Name, role, jacket, skin, hair style.
OPERATORS = (
    ("Imani Diallo", "SOC analyst", "#50cbff", "#99583d", 0),
    ("Leo Santos", "Field engineer", "#ffb456", "#ce8659", 1),
    ("Aya Kim", "Risk officer", "#ca9aff", "#ecc096", 2),
    ("Sam Okoro", "Exercise lead", "#49deac", "#71412f", 3),
)


@dataclass(frozen=True)
class Contact:
    name: str
    role: str
    line: str
    after: str


LOCALS = {
    "campus": (
        Contact(
            "Lena Park",
            "Employee",
            "My team still sees a former employee in the directory. Can you review offboarding?",
            "We've moved our work to the spare desk.",
        ),
        Contact(
            "Jon Vega",
            "Access guard",
            "I check badges against today's approved staff list.",
            "WS-07 is isolated. I've logged the access change.",
        ),
    ),
    "soc": (
        Contact(
            "Nia Bello",
            "SOC analyst",
            "Our console is quiet. Ask Chen at the NOC about the missing logs.",
            "The backlog arrived. Capture the database alert before the DNS alert.",
        ),
    ),
    "data": (
        Contact(
            "Idris Holt",
            "Recovery engineer",
            "Our last backup passed its checksum. We still need a recovery drill.",
            "Telemetry is back. We can monitor the next recovery drill.",
        ),
    ),
    "lab": (
        Contact(
            "Commander Reyes",
            "Red Team commander",
            "My authorization covers only two simulated controls at HQ.",
            "Both boundaries held. Check the report for missing evidence.",
        ),
        Contact(
            "Echo",
            "Simulated adversary",
            "I'm a training projection. My two test signals are already in your packet list.",
            "The exercise is over. Compare the observed denies with your case file.",
        ),
    ),
    "hq": (
        Contact(
            "Commander Morgan",
            "Purple Team commander",
            "Start with Chen at Network Operations. Then visit the SOC and Reyes in the lab.",
            "The board needs a debrief. Ask Bennett about the next shift.",
        ),
        Contact(
            "Dara Silva",
            "Security guard",
            "Use the south doors. Your badge covers all nine sites.",
            "The incident is closed. I've stood down the extra patrol.",
        ),
    ),
    "noc": (
        Contact(
            "Engineer Chen",
            "Network engineer",
            "R-01 is saturated. Inspect the queue and reserve capacity for Syslog.",
            "Syslog now has five priority slots. The other queues are still congested.",
        ),
    ),
    "hospital": (
        Contact(
            "Dr Mira Kone",
            "Continuity lead",
            "We need a time limit for restoring the scheduling service.",
            "The recovery team can see service events again.",
        ),
    ),
    "grc": (
        Contact(
            "Sofia Marin",
            "GRC officer",
            "Before the audit, check isolation, evidence and delivery. Record open risks.",
            "Audit filed. Keep the exercise report with the supporting evidence.",
        ),
    ),
    "bank": (
        Contact(
            "Director Bennett",
            "Executive",
            "I need an independent review of flagged transfers before sign-off.",
            "The incident is closed. Let's review the team's response time.",
        ),
    ),
}


def dialogue(site, index, s):
    person = LOCALS[site][index]
    review = joint.assess(s)
    if review.opened and not index:
        if site == "data":
            if not review.source:
                return "The local copy is fast but loses half an hour of work. Our tolerance is fifteen minutes."
            return f"The tested configuration took {review.minutes} minutes to recover. Data loss was {review.loss} minutes."
        if site == "grc" and review.source:
            if review.treatment == "accepted" and not review.recovery_ok:
                return "I recorded the exception. The fifteen-minute recovery point target is still unmet."
            return f"R-05 is {review.treatment}. Residual risk is {review.risk} out of 20. My acceptance limit is 12."
        if site == "hq" and not s.completed:
            return (
                "HQ-05 is active. Next stop: "
                + joint.guidance(s)[0]
                + ". Check the workstation."
            )
    changed = {
        "lab": s.validated,
        "hq": s.completed,
        "bank": s.completed,
        "grc": s.completed,
        "campus": s.quarantined,
    }.get(site, s.qos)
    if site == "campus" and not index and s.quarantined and not investigated(s):
        return "We had to stop work. Next time, please arrange a spare desk first."
    if site == "soc" and s.qos and (s.quarantined or evidence(s)):
        return f"The SOC filed {len(evidence(s))} of two alerts. Review the case file."
    return person.after if changed else person.line


def progress(db):
    result = {
        "operator": None,
        "place": "city",
        "outside": "hq",
        "beside": None,
        "met": [],
        "cleared": [],
        "version": 0,
    }
    db.execute(
        "CREATE TABLE IF NOT EXISTS field_log(id INTEGER PRIMARY KEY, action TEXT NOT NULL)"
    )
    for version, action in db.execute("SELECT id,action FROM field_log ORDER BY id"):
        apply(result, action)
        result["version"] = version
    return result


def apply(w, action):
    place = w["place"]
    if action.startswith("pick ") and action in {
        f"pick {i}" for i in range(len(OPERATORS))
    }:
        w["operator"] = int(action[-1])
        return "Operator on duty."
    if w["operator"] is None:
        raise ValueError("Select an operator first.")
    if place == "city" and action.startswith("enter ") and action[6:] in SITES:
        w["place"] = action[6:]
        return SITES[w["place"]].name
    if place in SITES:
        if action == "leave":
            w.update(place="city", outside=place, beside=None)
            return "Back on patrol."
        if action in {f"talk {i}" for i in range(len(LOCALS[place]))}:
            w["beside"] = int(action[-1])
            key = place + action[-1]
            if key not in w["met"]:
                w["met"].append(key)
            return LOCALS[place][int(action[-1])].name
        if (
            action in ("answer 0", "answer 1")
            and place + "0" in w["met"]
            and place not in w["cleared"]
        ):
            if int(action[-1]) != SITES[place].answer:
                raise ValueError("Review the briefing and try again.")
            w["cleared"].append(place)
            return (
                "All nine site checks complete!"
                if len(w["cleared"]) == len(SITES)
                else "Site check complete. Return to the city to continue."
            )
    raise ValueError("Unavailable at this location.")


def field(store, action=None, version=None):
    with closing(sqlite3.connect(store.db)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        w = progress(db)
        message = ""
        if action is not None:
            if w["version"] != version:
                raise ValueError("City view changed. Please retry.")
            message = apply(w, action)
            w["version"] = db.execute(
                "INSERT INTO field_log(action) VALUES(?)", (action,)
            ).lastrowid
    return w, message


def station_options(s, place):
    if not s.quarantined or not s.qos or s.completed:
        return {}
    choices = {
        action: joint.label(action)
        for action in joint.options(s)
        if joint.LOCATIONS[joint.ACTIONS[action][0]] == place
    }
    review = joint.assess(s)
    if place == "grc" and (review.sealed or not review.opened):
        choices["grc audit"] = (
            "Submit joint audit" if review.sealed else "Standard audit · close incident"
        )
    return choices


def operate(engine, action, version):
    w, _ = field(engine.store)
    if w["version"] != version:
        raise ValueError("City view changed. Please retry.")
    _, _, payload = action.partition(" ")
    revision, _, command = payload.partition(" ")
    if command not in station_options(engine.state, w["place"]):
        raise ValueError("Decision unavailable at this station.")
    return engine.execute(command, expected_revision=int(revision))


def view(engine, route, nonce, message):
    s = engine.state
    w, _ = field(engine.store)
    place = w["place"]
    people = []
    task = None
    dispatch = briefing(s)[1]
    if s.quarantined and s.qos and not s.completed:
        destination, brief = joint.guidance(s)
        dispatch = f"{destination} · {brief}"
    if place in SITES:
        people = [
            [p.name, p.role, dialogue(place, i, s)] for i, p in enumerate(LOCALS[place])
        ]
        site = SITES[place]
        task = [site.task, site.options, site.tool, engine.execute(site.tool)]
        if place in joint.LOCATIONS.values() and s.quarantined:
            task[2:] = ["HQ-05", joint.coverage(s)]
    data = dict(
        w,
        sites=[[k, v.name, v.sign, v.color, v.floors] for k, v in SITES.items()],
        operators=OPERATORS,
        people=people,
        task=task,
        turn=s.turn,
        commands={
            f"ops {s.revision} {key}": label
            for key, label in station_options(s, place).items()
        },
    )
    root = Path(__file__).parent
    css = (root / "city.css").read_text(encoding="utf-8")
    script = (root / "city.js").read_text(encoding="utf-8")
    payload = json.dumps(data).replace("<", "\\u003c")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Port Meridian · Aegis Omega</title><style>{css}</style>
    <header><b>◈ AEGIS <em>/</em> OMEGA</b><span>PORT MERIDIAN &nbsp; / &nbsp; {clock(s.revision)} &nbsp; • &nbsp; {s.alert}</span><a href="{route}">Operations desk ↗</a></header>
    <main><section><canvas width="1100" height="800" aria-label="Walkable city and interiors"></canvas>
    <div id="hint"></div></section><aside><small>FIELD OPERATIONS &nbsp; / &nbsp; {len(w["cleared"])} OF 9</small><h1>{SITES[place].name if place in SITES else "Port Meridian"}</h1>
    <form method="post"><input type="hidden" name="version" value="{w["version"]}"><div id="status">{escape(message)}</div>
    <div id="panel"></div></form><hr><small>THE SILENT BREACH · {s.budget} CR</small><p>{escape(dispatch)}</p>
    <p class="keys">WASD / arrows · Walk<br>E · Interact &nbsp; Shift · Run<br>Click a destination to approach it.</p></aside></main>
    <script nonce="{nonce}">const world={payload};\n{script}</script></html>"""
