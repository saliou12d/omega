"""Offline single-router model. No host interfaces or sockets."""

from dataclasses import dataclass
from typing import NamedTuple

VLANS = {
    "WS-07": 10,
    "APP-01": 20,
    "DB-01": 30,
    "SIEM-01": 40,
    "DNS-EXT-01": "external",
}


class Packet(NamedTuple):
    src: str
    dst: str
    protocol: str
    service: str
    port: int


PACKETS = {
    "0003": Packet("WS-07", "DB-01", "TCP", "PostgreSQL", 5432),
    "0004": Packet("APP-01", "SIEM-01", "UDP", "Syslog", 514),
    "0005": Packet("APP-01", "DNS-EXT-01", "UDP", "DNS", 53),
}

# Directional extended ACL entries. Default deny for unlisted traffic.
RULES = {
    ("WS-07", "DB-01", "TCP", 5432): ("ACL-110 Rule 20", False),
    ("APP-01", "SIEM-01", "UDP", 514): ("ACL-120", True),
    ("APP-01", "DNS-EXT-01", "UDP", 53): ("ACL-130 Rule 10", False),
}


@dataclass(frozen=True)
class Queue:
    load: int = 100
    capacity: int = 100
    reserved: int = 5

    def admits(self, priority):
        # One synthetic packet arrives after best-effort traffic.
        occupied = min(
            self.load, self.capacity - self.reserved if priority else self.capacity
        )
        return occupied < self.capacity


class Decision(NamedTuple):
    status: str
    reason: str


def neighbors(state):
    return tuple(node for node in VLANS if node != "WS-07" or not state.quarantined)


def inspect_packet(state, p, queue=Queue()):
    if p.src not in neighbors(state) or p.dst not in neighbors(state):
        return Decision("ISOLATED", "quarantine")
    acl, allow = RULES.get((p.src, p.dst, p.protocol, p.port), ("Implicit deny", False))
    if not allow:
        return Decision("BLOCKED", acl)
    priority = state.qos and (p.protocol, p.port) == ("UDP", 514)
    if not queue.admits(priority):
        return Decision("DROPPED", acl + " permit / R-01 congestion")
    return Decision(
        "PERMITTED", acl + (" / priority queue" if priority else " / best effort")
    )


def trace(state, key):
    return inspect_packet(state, PACKETS[key])


def audit(state):
    checks = {
        "WS-07 isolation": "WS-07" not in neighbors(state),
        "Syslog delivery": trace(state, "0004").status == "PERMITTED",
        "DNS filtering": trace(state, "0005").status == "BLOCKED",
        "exercise evidence": state.validated,
    }
    return tuple(name for name, ok in checks.items() if not ok)
