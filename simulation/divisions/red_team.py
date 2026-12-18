"""HQ-04 authorizes only two built-in synthetic control checks."""

from simulation.network import trace

from .blue_team import detected, evidence, response

PLANS = {"red plan database": ("0003", "0005"), "red plan dns": ("0005", "0003")}
RUN = "red exercise"
SCOPE = "HQ-04 / Synthetic HQ only / database #0003 and DNS #0005 / closes at isolation"


def plan(state):
    return next((PLANS[e.action] for e in state.history if e.action in PLANS), None)


def authorize(state, action):
    if state.validated or plan(state) or not state.qos:
        raise ValueError("Plan once after Syslog recovery and before validation.")
    order = PLANS[action]
    return f"{SCOPE}. Approved order: {order[0]} then {order[1]}."


def exercise(state):
    order = plan(state)
    if not order or state.validated or state.quarantined:
        raise ValueError("An active HQ-04 plan is required.")
    checks = [trace(state, key) for key in order]
    if any(check.status != "BLOCKED" for check in checks):
        raise ValueError("Deny rules unverified")
    saved = evidence(state)
    lines = [
        f"#{k} {check.reason} BLOCKED / {'documented' if k in saved else 'evidence gap'}"
        for k, check in zip(order, checks, strict=True)
    ]
    return (
        f"HQ-04 | Controls 2/2 | Detected {len(detected(state))}/2 | Evidence {len(saved)}/2 | {response(state)} | "
        + " | ".join(lines)
    )


def report(state):
    for event in state.history:
        if event.action in (RUN, "red validate"):
            return event.report
    order = plan(state)
    return SCOPE + (
        f" | Approved: {order[0]} then {order[1]}" if order else " | Awaiting plan"
    )
