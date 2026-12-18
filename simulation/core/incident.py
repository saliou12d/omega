"""Rebuild the incident desk from immutable campaign events."""

TRIAGE = "blue correlate"


def clock(revision):
    minutes = 480 + 15 * revision
    return f"{minutes // 60:02}:{minutes % 60:02}"


def investigated(state):
    return any(event.action == TRIAGE for event in state.history)


def journal(state):
    actions = {event.action for event in state.history}
    return (
        (
            "M01",
            "Diagnose congestion",
            "done"
            if "diagnose congestion" in actions
            else "skipped"
            if state.qos
            else "open",
        ),
        ("M02", "Restore Syslog", "done" if state.qos else "open"),
        (
            "SOC",
            f"Evidence {sum(a.startswith('blue collect ') for a in actions)}/2",
            "done"
            if {"blue collect 0003", "blue collect 0005"} <= actions
            else "expired"
            if state.quarantined
            else "optional",
        ),
        (
            "M03",
            "Correlate alerts",
            "done"
            if investigated(state)
            else "skipped"
            if state.quarantined
            else "optional",
        ),
        ("M04", "Validate boundaries", "done" if state.validated else "open"),
        ("IR", "Isolate WS-07", "done" if state.quarantined else "open"),
        *(
            (
                (
                    "HQ-05",
                    "Recovery drill",
                    "done"
                    if actions
                    & {"engineering restore local", "engineering restore replica"}
                    else "open",
                ),
                (
                    "R-05",
                    "Risk decision",
                    "done" if actions & {"grc accept", "grc mitigate"} else "open",
                ),
                ("PURPLE", "Retest", "done" if "purple retest" in actions else "open"),
            )
            if "purple review" in actions
            else ()
        ),
        ("M05", "Submit audit", "done" if state.completed else "open"),
    )


def timeline(state):
    lines = ["08:00  SOC / APP-01 logs missing. Last delivery unconfirmed."]
    restored = False
    for event in state.history:
        time = clock(event.revision)
        lines.append(f"{time}  {event.action} / {event.report}")
        if event.action == "configure qos syslog":
            restored = True
            lines.append(f"{time}  SIEM / Two denied flows recovered from the backlog.")
        if event.revision == 2 and not restored:
            lines.append(f"{time}  ESCALATION / Monitoring gap reached 30 minutes.")
        if event.action == "blue quarantine ws-07":
            detail = (
                "Staff moved to a spare desk."
                if investigated(state)
                else "Help desk reports a work stoppage."
            )
            lines.append(f"{time}  OPERATIONS / {detail}")
    return lines


def briefing(state):
    if state.completed:
        return (
            "Closed",
            f"{state.revision * 15} minutes elapsed. {state.budget} credits remaining.",
        )
    if not state.qos:
        if state.revision >= 2:
            return (
                "Escalated",
                "Monitoring gap exceeds the shift target. Prioritize Syslog.",
            )
        return "Missing logs", "Restore monitoring by 08:30 to avoid escalation."
    if state.quarantined:
        return "Contained", "WS-07 disconnected. Review the audit evidence."
    if investigated(state):
        return (
            "Staff notified",
            "A spare desk is ready. Isolation will preserve morale.",
        )
    return (
        "Two alerts",
        "Compare the sources before isolation or accept a two-point morale loss.",
    )


def show_journal(state):
    return "\n".join(
        f"{key}  {status.upper():8} {title}" for key, title, status in journal(state)
    )
