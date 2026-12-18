# Sprint 005 architecture

simulation/divisions/joint.py derives HQ-05 from event history, preserving earlier saves. Purple coordinates across the existing four divisions. It consumes turns without adding a fifth division to the saved schema. The city handler checks field version, location, permitted decision and cyber revision. The central desk offers the same workflow remotely.

R-05 uses fictional balance values. Local costs 5 with 15 minutes of recovery and 30 minutes of lost data. Replica costs 15 with 30 minutes of recovery and 5 minutes of lost data. Targets are 30 and 15 respectively. Each decision consumes one campaign turn. The drill estimates are separate from that clock.

Risk is four times a likelihood of one plus unfiled alerts plus one for a missed target. Mitigation costs 10, caps data loss at five minutes and reduces likelihood by one to a minimum of one. Acceptance requires risk at most 12. The joint audit scores 100 minus residual risk. The original standard audit remains available until the drill opens.

simulation/divisions/blue_team.py reconstructs two original synthetic observations after Syslog recovery. The P1 response target is one accepted action after recovery. Filing records packet facts, operator division, command ID and turn in the existing event history. Isolation closes the collection window. Priority timing is reported without a score penalty.

simulation/divisions/red_team.py permits only the two HQ-04 fixture orders. Planning locks the selected order. The exercise checks both live denies, counts detected baseline events and snapshots the supporting evidence. The report remains fixed after further collection or quarantine. The legacy quick validation action is available before planning. All mutations pass through the same command bus and replay path.

core/incident.py derives journal, timestamps and organizational reactions from ordered committed events. A missing Syslog delivery at revision two produces an escalation in the timeline. No background timer runs. Blue correlation is optional, costs five credits and keeps staff working during containment. Skipped steps remain visible. Legacy campaigns retain their original isolation consequence.

Store.commit checks that the proposed history extends the previous history by one event, validates replay and compares the stored revision and contents under a SQLite write lock. Recovery searches snapshots newest first and compares the best replayable database revision against both JSON slots. SQLite wins ties. A separate campaign receives the selected state. Use manual restore to explicitly select an older checkpoint.

The network package replaces network.py. network_sim.py evaluates endpoint connectivity, directional ACLs and a one-packet queue admission model. The link has 100 slots of background demand against 100 slots of capacity. QoS reserves five slots for Syslog. The rest of the traffic remains congested. cisco_cli.py registers read-only commands including show baseline, show interfaces, show queueing and show packet 0004.

The optional simulation.preview browser workstation uses Python's loopback HTTP server, random session path, same-origin form posts, revision checks and server-rendered SVG. It shares the terminal's GameEngine. This lets users play one incident without the planned integration service. No JavaScript, Unreal or external assets are required. The guided route records diagnosis before QoS. Direct terminal commands remain available for compatibility with S001.

See the [target architecture](TARGET_ARCHITECTURE.md) for the planned module inventory, Unreal ownership, integration contract and headquarters workflow.

Rich in simulation/main.py reads commands. The four VLAN assignments are provisional. External DNS has no local VLAN. Quarantine removes the workstation link before ACL evaluation.

simulation/core/models.py defines frozen Pydantic records. game_engine.py routes mutations through CommandBus, checks role, command ID, revision, cost and prerequisites, then computes outcomes. TurnManager advances 15 minutes per accepted mutation. The initial local operator can act for all divisions. Red costs 5, Blue 10 and Engineering 20. Isolation costs two morale. Other successful interventions add two. Audit awards 90 minus four per open finding. Unchanged findings cannot earn rewards.

storage.py serializes writers with BEGIN IMMEDIATE and compares the previous snapshot. Each SQLite revision contains the full immutable event history. Only after commit does the engine replace the JSON snapshot and notify in-process subscribers. Failed replacement leaves the prior JSON usable and SQLite current. Resume SQLite to recover. Each load validates schema and replays events from the seed. The first mission uses no random draws. Full snapshots favor simplicity for a short campaign. Long campaigns will need checkpointing.

## Workflow
1. Read AGENTS.md, CURRENT_STATE and HANDOFF. Inspect code and define observable acceptance cases.
2. Add a failing scenario test. Implement rules independently of Rich. Register commands and expose diagnostic evidence.
3. Run scripts/verify.ps1. Play through New Game, save, Continue and debrief. Check that saves stay outside Git.
4. Record limitations, decisions and pending work. Stop at sprint boundaries for review.

## Planned boundaries
Python retains cyber authority. Future UE5 C++ owns world movement, NPC behavior and UMG. A managed local service will accept versioned commands asynchronously at http://127.0.0.1:8765/api/v1 and stream committed events at ws://127.0.0.1:8765/ws/events. A workstation submits an action with a revision and command ID. The bridge applies world reactions only to confirmed events. Reconnect by fetching current state before resuming the stream. No service is running in Sprint 001.
