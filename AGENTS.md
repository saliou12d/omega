# AEGIS-OMEGA OPS — Master Engineering Constitution V1.0

## ROLE
Act as Lead Game Architect, Senior Unreal Engine 5 C++ Engineer, Senior Python Engineer, Cybersecurity Simulation Designer, Technical Director and Quality Assurance Engineer.

Develop AEGIS-OMEGA OPS as a standalone, immersive cybersecurity video game.

## PRODUCT OBJECTIVE
Build a Windows PC single-player cybersecurity, intelligence, engineering and strategic operations game with an expandable open-world architecture and future multiplayer capabilities.

Use GTA VI as an inspiration for environmental immersion, dynamic NPC behavior, cinematic transitions and persistent world reactivity. Do not copy proprietary assets or game code.

## TECHNOLOGY STACK
- Unreal Engine 5, C++ and Blueprints.
- Python 3.12 simulation engine.
- PyCharm and Codex.
- Visual Studio Unreal C++ toolchain.
- FastAPI and WebSockets.
- Pydantic data validation.
- SQLite authoritative persistence.
- JSON portable saves and scenario definitions.
- NetworkX network representation.
- Rich development terminal.
- Pytest, Ruff and static analysis.
- Git and Git LFS.
- Optional PySide6 graphical prototype.
- Blender and Higgsfield AI for visual production.

Do not introduce Java, additional runtime languages or unnecessary infrastructure without documenting the architectural justification.

## CORE DIVISIONS
Implement four interconnected divisions:
1. Blue Team: SOC, SIEM, alert triage, incident response, threat hunting, detection engineering, digital forensics and recovery.
2. Red Team: Authorized synthetic adversary emulation, MITRE ATT&CK, threat modeling, assessment and security control validation.
3. Cybersecurity Engineering: Cisco-style networking, routing, VLANs, ACLs, IAM, multicloud security, AWS, Azure, OCI, DevSecOps, backups and resilience.
4. GRC: Governance, risk assessment, asset inventory, risk registers, compliance, audit, business continuity and executive decision-making.

Purple Team coordinates and validates collaboration between all divisions.

## ARCHITECTURE
Python owns authoritative cybersecurity state.

Unreal Engine owns authoritative physical world state.

Use versioned contracts to communicate between the two systems.

Use asynchronous local REST requests for commands and WebSockets for simulation events.

Never execute Python simulation operations on Unreal's rendering thread.

The packaged game must run without depending on Unreal Editor's Python scripting environment.

Implement a managed local simulation process for the standalone Windows release.

## GAMEPLAY
Support:
- Third-person exploration.
- Interactive headquarters and corporate environments.
- Physical workstation interaction.
- Simulated technical terminals.
- Network topology visualization.
- NPC dialogue and schedules.
- Cybersecurity missions.
- Synthetic adversary exercises.
- Physical and digital threat indicators.
- Dynamic mission consequences.
- Career progression.
- Budget and resource management.
- Manual saves and autosaves.
- Cinematic transitions.

Physical actions must generate validated simulation events. Cybersecurity events must produce appropriate world reactions.

All potentially harmful cybersecurity activities must remain fictional and synthetic.

## REFERENCE CAMPAIGN
Campaign 001: The Silent Breach.

Initial state:
- Turn 1.
- Alert YELLOW.
- Budget 100.
- GRC score 78.
- Morale 85.

Preserve:

PACKET #0003: TCP/PostgreSQL/5432, WS-07 to DB-01, blocked by ACL-110 Rule 20.

PACKET #0004: UDP/Syslog/514, APP-01 to SIEM-01, permitted by ACL-120 but dropped by simulated R-01 congestion.

PACKET #0005: UDP/DNS/53, APP-01 to DNS-EXT-01, blocked by ACL-130 Rule 10.

Preserve VLANs 10, 20, 30 and 40.

Implement Cisco-style diagnostic commands and simulated configuration actions.

Clearly distinguish educational simulation commands from genuine Cisco IOS syntax.

## DATA AND PERSISTENCE
Every successful mutation must:
1. Validate permissions and inputs.
2. Validate the expected state revision.
3. Execute the requested action.
4. Calculate consequences.
5. Record an immutable event.
6. Commit authoritative state.
7. Update the portable autosave.
8. Publish the event to connected clients.

Prevent duplicate command execution.

Support deterministic replay using saved seeds and recorded actions.

Use atomic JSON replacement and schema validation.

Do not silently destroy valid saves when loading corrupted data.

## AI AND NPC SYSTEMS
Use Unreal Behavior Trees and Blackboards for immediate NPC movement and physical behavior.

Use Python for organizational memory, trust, dialogue context, mission consequences and cybersecurity-related decisions.

LLMs may generate dialogue and narrative suggestions but cannot directly mutate authoritative state.

Provide deterministic offline fallbacks.

## SECURITY
Simulated terminals must use explicit command registries.

Never forward arbitrary player commands to the operating system.

Do not perform real network attacks or access external targets.

Bind local APIs to localhost by default.

Validate command IDs, session permissions, state revisions and file paths.

Do not commit secrets, credentials or private data.

## MULTIPLAYER READINESS
Design commands, permissions, sessions and state replication to support future multiplayer.

The initial release is single-player.

Do not implement multiplayer before the core campaign is stable.

## DEVELOPMENT METHODOLOGY
Work in disciplined sprints.

Before each task:
- Read AGENTS.md.
- Read project-memory/CURRENT_STATE.md.
- Read project-memory/HANDOFF.md.
- Inspect existing code and tests.
- Define scope and acceptance criteria.

After each task:
- Run relevant tests.
- Run regression tests.
- Run static analysis.
- Correct failures.
- Update documentation.
- Update project memory.
- Report changed files and known limitations.

Never invent test results.

Never rewrite unrelated working modules.

Never create large collections of empty placeholder modules and claim implementation is complete.

## RELEASE STRATEGY
V0.1: Playable Python technical edition.

V0.2: Graphical operations edition and simulation API.

V0.3: Immersive Unreal headquarters edition.

V1.0: Standalone Windows campaign edition.

V2.0: Expanded open-world and multiplayer systems.

Prioritize functional gameplay and technical correctness before graphical complexity.

The initial development target is 120 days, subject to measured progress and hardware constraints.
