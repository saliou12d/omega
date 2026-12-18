"""Explicit fictional diagnostic registry."""

from functools import partial

from simulation.core.models import GameState

from .network_sim import PACKETS, RULES, VLANS, Queue, audit, neighbors, trace


def packet(state, key):
    p = PACKETS[key]
    result = trace(state, key)
    return f"#{key} {p.src} -> {p.dst} {p.protocol}/{p.service}/{p.port} {result.status} {result.reason}"


def packets(state):
    return "\n".join(packet(state, k) for k in PACKETS)


def interfaces(state):
    return "\n".join(
        f"R-01  {n:<12} {v!s:<8} {'up' if n in neighbors(state) else 'down (quarantine)'}"
        for n, v in VLANS.items()
    )


def queueing(state):
    q = Queue()
    return f"R-01 best-effort demand {q.load}/{q.capacity} slots | reserved for Syslog: {q.reserved if state.qos else 0} | #0004 {trace(state, '0004').status}"


def rules(state):
    return (
        "\n".join(
            f"{acl} {'permit' if allow else 'deny'} {src} -> {dst} {proto}/{port}"
            for (src, dst, proto, port), (acl, allow) in RULES.items()
        )
        + "\nImplicit deny"
    )


DIAGNOSTICS = {
    "show vlan": lambda s: "\n".join(f"{n} VLAN {v}" for n, v in VLANS.items()),
    "show interfaces": interfaces,
    "show ip route": lambda s: "R-01 connected: " + ", ".join(neighbors(s)),
    "show access-lists": rules,
    "show packets": packets,
    "show baseline": lambda s: packets(GameState(seed=s.seed)),
    "show queueing": queueing,
    "show policy-map": lambda s: (
        "R-01 congested / Syslog " + ("priority" if s.qos else "best effort")
    ),
    "show findings": lambda s: ", ".join(audit(s)) or "All controls effective",
    "show history": lambda s: (
        "\n".join(f"{e.revision} {e.action} | {e.report}" for e in s.history)
        or "No events"
    ),
    **{f"show packet {key}": partial(packet, key=key) for key in PACKETS},
}
