"""Recovered SOC observations retain the original pre-containment facts."""

from simulation.core.incident import clock
from simulation.core.models import GameState
from simulation.network import PACKETS, trace

PRIORITIES = {"0003": "P1", "0005": "P2"}
CAPTURES = {f"blue collect {key}": key for key in PRIORITIES}


def observation(key):
    p = PACKETS[key]
    decision = trace(GameState(), key)
    return f"{PRIORITIES[key]} #{key} {p.src} -> {p.dst} | {p.service} | {decision.status} by {decision.reason}"


def evidence(state):
    return {CAPTURES[e.action]: e for e in state.history if e.action in CAPTURES}


def detected(state):
    if not state.qos:
        return ()
    return tuple(k for k in PRIORITIES if trace(GameState(), k).status == "BLOCKED")


def response(state):
    restored = next(
        (e.revision for e in state.history if e.action == "configure qos syslog"), None
    )
    if restored is None:
        return "Awaiting logs"
    first = evidence(state).get("0003")
    if first:
        return "P1 on time" if first.revision == restored + 1 else "P1 late"
    if state.quarantined:
        return "P1 missed"
    return "P1 due next turn" if state.revision == restored else "P1 overdue"


def alerts(state):
    if not state.qos:
        return "SIEM offline. Restore Syslog to receive the backlog."
    saved = evidence(state)
    return (
        response(state)
        + "\n"
        + "\n".join(
            f"{observation(k)} | {'filed' if k in saved else 'expired' if state.quarantined else 'open'}"
            for k in detected(state)
        )
    )


def case_file(state):
    return (
        "\n".join(
            f"{clock(e.revision)} / Blue / {e.command_id} / {e.report}"
            for e in evidence(state).values()
        )
        or "No evidence collected."
    )


def collect(state, action):
    if not state.qos or state.quarantined:
        raise ValueError("Collect after Syslog recovery and before containment.")
    key = CAPTURES[action]
    return f"Filed {observation(key)}"
