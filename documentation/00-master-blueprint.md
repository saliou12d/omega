# AEGIS-OMEGA OPS • Development blueprint V1.0

Start with the [engineering constitution](../AGENTS.md). Compare the [running Sprint 001 design](ARCHITECTURE.md) with the [planned Python, Unreal and NPC architecture](TARGET_ARCHITECTURE.md). The [roadmap](../ROADMAP.md) covers section 10 and all 15 sprints.

## 8. Campaign data

The planned game-data tree separates authored scenarios from player saves. Sprint 001 defines the incident in Python. These paths describe future content.

| Folder | Planned contents |
|---|---|
| campaigns/ | campaign_001_silent_breach.json, campaign_002_identity_crisis.json, campaign_003_cloud_failure.json, campaign_004_broken_trust.json, campaign_005_national_crisis.json |
| missions/ | blue_team, red_team, engineering, grc, purple_team |
| scenarios/ | network, identity, endpoint, multicloud, data_protection, business_continuity |
| topologies/ | headquarters.json, hospital.json, bank.json, cloud_enterprise.json |
| characters/ | commander_morgan.json, commander_reyes.json, engineer_chen.json, director_bennett.json |
| localization/ | en.json, es.json, fr.json |

Additional folders cover dialogues, detection_rules, synthetic_logs, threat_profiles, control_catalogs, risk_templates, tutorials and achievements.

### 8.1 Campaign 001 • The Silent Breach

Start on turn 1 at YELLOW with budget 100, GRC 78 and morale 85%. Preserve VLANs 10, 20, 30 and 40, the simulated Cisco-style diagnostics and the original packet evidence as live outcomes change.

| Packet | Flow | Initial outcome |
|---|---|---|
| #0003 | WS-07 → DB-01, TCP/PostgreSQL/5432 | BLOCKED by ACL-110 Rule 20 |
| #0004 | APP-01 → SIEM-01, UDP/Syslog/514 | ACL-120 permits it, then R-01 congestion causes DROPPED |
| #0005 | APP-01 → DNS-EXT-01, UDP/DNS/53 | BLOCKED by ACL-130 Rule 10 |

| Mission | Objective | Sprint 004 coverage |
|---|---|---|
| M01 Network Failure | Diagnose R-01 congestion | Guided diagnosis with packet, interface and queue evidence |
| M02 Missing Telemetry | Restore Syslog delivery | QoS changes #0004 to PERMITTED |
| M03 Suspicious Activity | Investigate database and DNS events | Optional alert correlation and staff handover |
| M04 Boundary Validation | Validate segmentation controls | HQ-04 exercise with scoped checks, response timing and evidence report |
| M05 Emergency Audit | Record risks and compliance evidence | Audit findings and history, no risk register yet |
| M06 Identity Crisis | Investigate employee offboarding | Planned |
| M07 Cloud Recovery | Restore backups within recovery time and recovery point objectives | Planned |
| M08 Joint Operations | Complete a Purple Team exercise | Planned |

The current terminal closes one incident. Separate mission progression is pending. Qualify mission IDs by campaign so M06 and campaign 002 can share a title without sharing progress.

## 9. Development workflow

Read [current state](../project-memory/CURRENT_STATE.md), [handoff](../project-memory/HANDOFF.md) and [completed tasks](../project-memory/COMPLETED_TASKS.md) before changing scope. Check DECISIONS.md, KNOWN_ISSUES.md and NEXT_TASKS.md. Record decisions, implementation notes and test evidence as work lands. Keep completed work and approval status separate.

Current verification uses scripts/verify.ps1, tests/test_campaign.py and .github/workflows/check.yml. The following inventory tracks future deliverables.

| Area | Planned files or directories |
|---|---|
| documentation/ | 01-game-design-document.md, 02-technical-design-document.md, 03-system-architecture.md, 04-python-engine.md, 05-unreal-architecture.md, 06-network-simulation.md |
| Division designs | 07-blue-team-design.md, 08-red-team-design.md, 09-engineering-design.md, 10-grc-design.md, 11-purple-team-design.md |
| Systems and release | 12-ai-and-npc-design.md, 13-multiplayer-design.md, 14-persistence-design.md, 15-security-model.md, 16-testing-strategy.md, 17-development-roadmap.md, 18-release-playbook.md |
| project-memory/ | architecture-decisions/, implementation-notes/, test-results/ |
| contracts/ | openapi.yaml, command.schema.json, event.schema.json, game-state.schema.json, save-game.schema.json |
| harness/ | run.py, scenario_runner.py, replay_engine.py, regression_runner.py, benchmark.py, fixtures/, scenarios/, assertions/ |
| tests/ | unit/, integration/, regression/, end_to_end/, security/, conftest.py |
| scripts/ | setup.ps1, start-dev.ps1, start-simulation.ps1, start-game.ps1, run-tests.ps1, build-simulation.ps1, package-game.ps1, verify-release.ps1 |
| .github/workflows/ | python-ci.yml, security-checks.yml, release.yml |

## 11. Development environment

Sprint 001 used PyCharm, Python 3.14.5, Codex CLI, Git and Git LFS tooling. Python 3.12 remains the target. Verify the complete dependency set there. Before S008, verify Unreal Engine 5, Visual Studio 2022 with Game development with C++ and a compatible Windows SDK. Blender is planned for asset work.

| Hardware | Evidence | Planning guidance |
|---|---|---|
| RAM | 16 GB reported | 32 GB preferred, 64 GB ideal |
| Internal SSD | 525 GB reported | 1–2 TB preferred |
| External storage | 2 TB WD My Book reported | Backups and archived assets |
| CPU | Intel Core i5-10210U detected | Measure Unreal compilation time |
| GPU | Intel UHD Graphics detected | Benchmark headquarters before selecting graphics targets |
