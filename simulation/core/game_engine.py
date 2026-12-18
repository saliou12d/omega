from simulation.divisions import blue_team, joint, red_team
from simulation.network import DIAGNOSTICS as NETWORK_COMMANDS
from simulation.network import audit, trace

from .incident import TRIAGE, clock, investigated, show_journal, timeline
from .models import Command, Event, GameState

DIAGNOSTICS = {
    "show coverage": joint.coverage,
    "show risks": joint.risks,
    "show alerts": blue_team.alerts,
    "show evidence": blue_team.case_file,
    "show exercise": red_team.report,
    **NETWORK_COMMANDS,
    "show journal": show_journal,
    "show timeline": lambda s: "\n".join(timeline(s)),
}

ACTIONS = {
    **joint.ACTIONS,
    **{
        cmd: ("Blue", 0, f"File recovered alert #{key}")
        for cmd, key in blue_team.CAPTURES.items()
    },
    **{
        cmd: ("Red", 0, f"Request HQ-04 starting with #{order[0]}")
        for cmd, order in red_team.PLANS.items()
    },
    red_team.RUN: ("Red", 5, "Run the approved synthetic controls and seal the report"),
    TRIAGE: (
        "Blue",
        5,
        "Compare recovered alerts and arrange a spare desk before isolation",
    ),
    "diagnose congestion": ("Engineering", 0, "Record R-01 queue saturation"),
    "red validate": ("Red", 5, "Verify the two deny rules before isolation"),
    "blue quarantine ws-07": (
        "Blue",
        10,
        "Disconnect WS-07 after collecting exercise evidence",
    ),
    "configure qos syslog": ("Engineering", 20, "Prioritize logs on R-01"),
    "grc audit": ("GRC", 0, "Review findings and close the incident"),
}


class GameClock:
    @staticmethod
    def display(state):
        return clock(state.turn - 1)


class TurnManager:
    @staticmethod
    def advance(state, event, division, cost, **changes):
        data = state.model_dump()
        for d in data["divisions"]:
            if d["name"] == division:
                d["operations"] += 1
        if event.action == "blue quarantine ws-07":
            if not investigated(state):
                data["player"]["morale"] -= 2
        elif event.action in (
            "red validate",
            red_team.RUN,
            "configure qos syslog",
        ) or changes.get("completed"):
            data["player"]["morale"] += 2
        data.update(
            turn=state.turn + 1,
            revision=event.revision,
            budget=state.budget - cost,
            history=(*state.history, event),
            **changes,
        )
        return GameState.model_validate(data)


class CommandBus:
    @staticmethod
    def apply(s: GameState, c: Command):
        if s.player.role != "operator" or c.action not in ACTIONS:
            raise ValueError("Unauthorized or unknown simulation command")
        if c.expected_revision != s.revision:
            raise ValueError("Stale revision")
        if any(e.command_id == c.command_id for e in s.history):
            raise ValueError("Duplicate command ID")
        division, cost, _ = ACTIONS[c.action]
        if cost > s.budget:
            raise ValueError("Insufficient budget")
        if s.completed or any(
            e.action == c.action for e in s.history if c.action != "grc audit"
        ):
            raise ValueError("Already completed")
        changes = {}
        if c.action in joint.ACTIONS:
            report = joint.resolve(s, c.action)
        elif c.action in blue_team.CAPTURES:
            report = blue_team.collect(s, c.action)
        elif c.action in red_team.PLANS:
            report = red_team.authorize(s, c.action)
        elif c.action == red_team.RUN:
            report = red_team.exercise(s)
            changes["validated"] = True
        elif division == "Red":
            if red_team.plan(s):
                raise ValueError("Use red exercise for the approved plan.")
            if any(trace(s, k)[0] != "BLOCKED" for k in ("0003", "0005")):
                raise ValueError("Deny rules unverified")
            changes["validated"] = True
            report = "Synthetic exercise confirmed both denies. Evidence sealed."
        elif c.action == TRIAGE:
            if not s.qos or s.quarantined:
                raise ValueError(
                    "Investigate after restoring Syslog and before isolating WS-07"
                )
            report = "#0003 came from WS-07, #0005 from APP-01. Both were blocked. Spare desk reserved."
        elif division == "Blue":
            if not s.validated:
                raise ValueError("Collect evidence first with red validate")
            changes["quarantined"] = True
            report = "WS-07 disconnected. Staff morale fell during isolation."
            if investigated(s):
                report = "WS-07 disconnected. Staff continued work at the spare desk."
        elif c.action == "diagnose congestion":
            if trace(s, "0004").status != "DROPPED":
                raise ValueError("Syslog delivery already restored")
            report = "R-01 congestion confirmed. ACL-120 permits the missing flow."
        elif division == "Engineering":
            changes["qos"] = True
            report = "SIEM-01 receives Syslog. Other queues remain congested."
        else:
            review = joint.assess(s)
            if review.opened and not review.sealed:
                raise ValueError("Finish HQ-05 before submitting the audit.")
            missing = audit(s)
            report = (
                "Open: " + ", ".join(missing)
                if missing
                else "Incident closed. Controls verified."
            )
            if any(e.action == c.action and e.report == report for e in s.history):
                raise ValueError("Findings unchanged")
            changes["compliance"] = 90 - 4 * len(missing)
            if review.sealed and not missing:
                changes["compliance"] = review.score
                result = (
                    "Recovery targets met"
                    if review.recovery_ok
                    else "RPO missed, exception accepted"
                )
                report = f"Incident closed. {result}. HQ-05 score {review.score}. Residual risk {review.risk}/20."
            if not missing:
                changes.update(completed=True, alert="GREEN")
        event = Event(
            revision=s.revision + 1,
            command_id=c.command_id,
            action=c.action,
            report=report,
        )
        return TurnManager.advance(s, event, division, cost, **changes)


def replay(seed, history):
    state = GameState(seed=seed)
    for e in history:
        state = CommandBus.apply(
            state,
            Command(
                command_id=e.command_id,
                expected_revision=e.revision - 1,
                action=e.action,
            ),
        )
        if state.history[-1] != e:
            raise ValueError("Invalid history")
    return state


class EventBus:
    def __init__(self):
        self.listeners = []

    def publish(self, event):
        for callback in tuple(self.listeners):
            callback(event)


class GameEngine:
    def __init__(self, store):
        self.store = store
        self.state = store.read()
        self.events = EventBus()

    def execute(self, text, *, command_id=None, expected_revision=None):
        action = " ".join(text.lower().split())
        if action in DIAGNOSTICS:
            return DIAGNOSTICS[action](self.state)
        rev = self.state.revision
        c = Command(
            action=action,
            command_id=f"turn-{rev + 1}" if command_id is None else command_id,
            expected_revision=rev if expected_revision is None else expected_revision,
        )
        new = CommandBus.apply(self.state, c)
        self.store.commit(self.state, new)
        self.state = new
        self.store.save(new, "auto")
        self.events.publish(new.history[-1])
        return new.history[-1].report
