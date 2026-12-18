"""HQ-05 tabletop recovery drill. Projections use only the saved event history."""

from dataclasses import dataclass

from simulation.network import audit, trace

from . import blue_team, red_team

REVIEW = "purple review"
LOCAL = "engineering restore local"
REPLICA = "engineering restore replica"
ACCEPT = "grc accept"
TREAT = "grc mitigate"
RETEST = "purple retest"
TARGET_TIME = 30
TARGET_LOSS = 15

ACTIONS = {
    REVIEW: ("Purple", 0, "Open HQ-05 joint review"),
    LOCAL: ("Engineering", 5, "Local backup · 15 min recovery / 30 min data loss"),
    REPLICA: ("Engineering", 15, "Replica · 30 min recovery / 5 min data loss"),
    ACCEPT: ("GRC", 0, "Accept documented residual risk"),
    TREAT: ("GRC", 10, "Add a standby copy and evidence review"),
    RETEST: ("Purple", 0, "Retest controls and seal the scorecard"),
}
LOCATIONS = {"Purple": "hq", "GRC": "grc", "Engineering": "data"}


@dataclass(frozen=True)
class Review:
    opened: bool
    source: str
    minutes: int
    loss: int
    evidence: int
    treatment: str
    sealed: bool

    @property
    def recovery_ok(self):
        return (
            bool(self.source)
            and self.minutes <= TARGET_TIME
            and self.loss <= TARGET_LOSS
        )

    @property
    def risk(self):
        # Fictional likelihood x impact scale. Mitigation cannot recreate missing evidence.
        likelihood = 1 + (2 - self.evidence) + (not self.recovery_ok)
        if self.treatment == "mitigated":
            likelihood = max(1, likelihood - 1)
        return likelihood * 4

    @property
    def score(self):
        return 100 - self.risk


def assess(s):
    actions = {e.action for e in s.history}
    source, minutes, loss = ("", 0, 0)
    if LOCAL in actions:
        source, minutes, loss = "Local", 15, 30
    elif REPLICA in actions:
        source, minutes, loss = "Replica", 30, 5
    if TREAT in actions:
        loss = min(loss, 5)
    treatment = (
        "mitigated" if TREAT in actions else "accepted" if ACCEPT in actions else "open"
    )
    return Review(
        REVIEW in actions,
        source,
        minutes,
        loss,
        len(blue_team.evidence(s)),
        treatment,
        RETEST in actions,
    )


def options(s):
    if s.completed or not (s.quarantined and s.qos and s.validated):
        return ()
    r = assess(s)
    if not r.opened:
        return (REVIEW,)
    if not r.source:
        return (LOCAL, REPLICA)
    if r.treatment == "open":
        return (ACCEPT, TREAT) if r.risk <= 12 else (TREAT,)
    return () if r.sealed else (RETEST,)


def label(action):
    _, price, description = ACTIONS[action]
    return f"{description} · {price} cr"


def guidance(s):
    available = options(s)
    if REVIEW in available:
        return (
            "Headquarters",
            "Open a joint recovery drill or take the standard audit at Governance.",
        )
    if LOCAL in available:
        return (
            "Data Center",
            "Choose a backup. Target recovery within 30 minutes and at most 15 minutes of lost data.",
        )
    if TREAT in available:
        return "Governance Offices", risks(s) + (
            "\nAbove tolerance. Mitigation required."
            if ACCEPT not in available
            else "\nAccept the exposure or pay to reduce it."
        )
    if RETEST in available:
        return "Headquarters", "Morgan needs the joint retest. " + risks(s)
    return "Governance Offices", "Retest sealed. Submit the audit. " + risks(s)


def risks(s):
    r = assess(s)
    if not r.source:
        return "R-05 | Owner: Chen | Awaiting recovery drill. RTO 30 min / RPO 15 min."
    return (
        f"R-05 | Owner: Chen | {r.source} | Recovery {r.minutes}/{TARGET_TIME} min | "
        f"Data loss {r.loss}/{TARGET_LOSS} min | {'PASS' if r.recovery_ok else 'MISS'}\n"
        f"Risk {r.risk}/20 | {r.treatment} | Acceptance limit 12 | SOC evidence {r.evidence}/2"
    )


def coverage(s):
    r = assess(s)
    validation = (
        "HQ-04"
        if any(e.action == red_team.RUN for e in s.history)
        else "Quick check"
        if s.validated
        else "Pending"
    )
    return (
        f"HQ-05 | {'Sealed' if r.sealed else 'In review' if r.opened else 'Standby'} | Red: {validation} | "
        f"Blue: {len(blue_team.detected(s))}/2 detected, {r.evidence}/2 filed\n"
        f"Telemetry: {trace(s, '0004').status} | DNS: {trace(s, '0005').status} | WS-07: {trace(s, '0003').status}\n"
        + risks(s)
    )


def resolve(s, action):
    if action not in options(s):
        raise ValueError("Decision unavailable. Check show coverage and show risks.")
    if action == REVIEW:
        return "HQ-05 opened. Test the backup at the data center before signing off."
    if action in (LOCAL, REPLICA):
        return ACTIONS[action][2] + ". Submit R-05 to Governance."
    if action == RETEST:
        if audit(s):
            raise ValueError("Retest failed. Inspect show findings.")
        return "HQ-05 retest complete. " + risks(s)
    if action == ACCEPT:
        return f"Marin recorded acceptance of R-05 at {assess(s).risk}/20 for this incident."
    return "Standby copy verified. Evidence review assigned. Original evidence gaps remain recorded."
