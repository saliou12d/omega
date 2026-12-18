# Blueprint V1.0 • Sections 4.2–7.2

This is the target architecture. [Sprint 001](ARCHITECTURE.md) describes the running game. Keep Python independently testable in PyCharm. Create each package with its first working feature and include __init__.py where appropriate.

## 4.2–4.3 Python package inventory under simulation/

- `divisions/` — `division_manager.py`, `division_model.py`, `resource_manager.py`, `morale_engine.py`, `relationships.py`
- `divisions/blue_team/` — `blue_engine.py`, `soc_operations.py`, `alert_manager.py`, `alert_triage.py`, `siem_engine.py`, `soar_engine.py`, `edr_simulator.py`, `detection_engine.py`, `detection_rules.py`, `incident_response.py`, `containment.py`, `eradication.py`, `recovery.py`, `threat_hunting.py`, `digital_forensics.py`, `evidence_manager.py`, `chain_of_custody.py`, `timeline_analysis.py`, `incident_reports.py`
- `divisions/red_team/` — `red_engine.py`, `authorization.py`, `rules_of_engagement.py`, `scope_manager.py`, `adversary_profiles.py`, `threat_modeling.py`, `attack_surface.py`, `ttp_catalog.py`, `synthetic_events.py`, `adversary_emulation.py`, `control_validation.py`, `segmentation_testing.py`, `identity_testing.py`, `egress_testing.py`, `assessment_reports.py`
- `divisions/engineering/` — `engineering_engine.py`, `infrastructure_manager.py`, `network_operations.py`, `configuration_manager.py`, `change_management.py`, `rollback_manager.py`, `system_hardening.py`, `patch_management.py`, `vulnerability_management.py`, `resilience.py`, `backup_recovery.py`
- `divisions/engineering/identity/` — `iam.py`, `entra_id.py`, `active_directory.py`, `offboarding.py`, `rbac.py`, `pam.py`, `mfa.py`, `zero_trust.py`
- `divisions/engineering/cloud/` — `cloud_engine.py`, `aws_simulator.py`, `azure_simulator.py`, `oci_simulator.py`, `cloud_networking.py`, `cloud_iam.py`, `cloud_security.py`, `disaster_recovery.py`
- `divisions/engineering/devsecops/` — `pipeline_engine.py`, `sast_simulator.py`, `dast_simulator.py`, `dependency_scanning.py`, `container_security.py`, `secrets_management.py`, `deployment_approval.py`
- `divisions/grc/` — `grc_engine.py`, `governance.py`, `asset_inventory.py`, `asset_classification.py`, `risk_register.py`, `risk_assessment.py`, `risk_scoring.py`, `risk_treatment.py`, `risk_acceptance.py`, `risk_appetite.py`, `control_catalog.py`, `control_assessment.py`, `compliance_engine.py`, `audit_engine.py`, `audit_evidence.py`, `audit_findings.py`, `policy_manager.py`, `exception_manager.py`, `third_party_risk.py`, `business_impact.py`, `business_continuity.py`, `disaster_recovery.py`, `executive_reports.py`
- `divisions/grc/frameworks/` — `nist_csf.py`, `nist_800_53.py`, `iso_27001.py`, `iso_27005.py`, `cis_controls.py`, `cobit.py`, `gdpr.py`, `nis2.py`
- `divisions/purple_team/` — `purple_engine.py`, `exercise_planner.py`, `exercise_authorization.py`, `detection_validation.py`, `control_effectiveness.py`, `coverage_matrix.py`, `remediation_tracking.py`, `retest_engine.py`, `exercise_reports.py`
- `network/` — `network_sim.py`, `topology.py`, `packet.py`, `packet_trace.py`, `packet_generator.py`, `routing.py`, `switching.py`, `vlan.py`, `subnet.py`, `acl.py`, `firewall.py`, `nat.py`, `arp.py`, `dns.py`, `dhcp.py`, `qos.py`, `congestion.py`, `latency.py`, `telemetry.py`
- `network/devices/` — `router.py`, `switch.py`, `workstation.py`, `server.py`, `database.py`, `siem.py`
- `terminals/` — `command_parser.py`, `command_registry.py`, `cisco_cli.py`, `linux_cli.py`, `powershell_cli.py`, `cloud_cli.py`, `siem_cli.py`, `kql_engine.py`, `terminal_history.py`
- `intelligence/` — `intelligence_engine.py`, `correlation.py`, `evidence_graph.py`, `confidence_scoring.py`, `intelligence_reports.py`
- `npc/` — `npc_engine.py`, `npc_model.py`, `dialogue_engine.py`, `personality.py`, `relationships.py`, `schedules.py`, `trust.py`, `decision_engine.py`
- `ai/` — `ai_gateway.py`, `local_provider.py`, `dialogue_provider.py`, `structured_output.py`, `safety_policy.py`, `deterministic_fallback.py`
- `missions/` — `mission_engine.py`, `campaign_engine.py`, `mission_loader.py`, `mission_validator.py`, `objectives.py`, `branching.py`, `consequences.py`, `rewards.py`
- `economy/` — `budget.py`, `personnel.py`, `procurement.py`, `resources.py`, `operating_costs.py`
- `memory/` — `memory_engine.py`, `player_decisions.py`, `incident_memory.py`, `npc_memory.py`, `organizational_memory.py`, `lessons_learned.py`
- `cinematics/` — `cinematic_engine.py`, `scene_selector.py`, `camera_director.py`, `tension_director.py`, `higgsfield_gen.py`
- `persistence/` — `database.py`, `repositories.py`, `persistence.py`, `save_manager.py`, `autosave.py`, `serialization.py`, `migrations.py`, `integrity.py`, `recovery.py`
- `api/` — `app.py`, `schemas.py`, `dependencies.py`, `authentication.py`, `websocket.py`
- `api/routes/` — `health.py`, `game.py`, `player.py`, `commands.py`, `network.py`, `incidents.py`, `divisions.py`, `grc.py`, `missions.py`, `saves.py`

## 4.4 Unreal project layout

Unreal Editor generates AegisOmegaOps.uproject and binary assets under game-client/. Config contains DefaultEngine.ini, DefaultGame.ini and DefaultInput.ini. Source contains AegisOmegaOps.Target.cs and AegisOmegaOpsEditor.Target.cs. Source/AegisOmegaOps contains AegisOmegaOps.Build.cs, AegisOmegaOps.h and AegisOmegaOps.cpp. Reserve Plugins/ for extensions.

Under Source/AegisOmegaOps/Public, each name below represents a .h file. Mirror folders under Private for .cpp implementations.

| Folder | Headers |
|---|---|
| Core | AegisGameMode, AegisGameState, AegisGameInstance |
| Player | AegisCharacter, AegisPlayerController, AegisPlayerState |
| Bridge | SimulationBridgeSubsystem, SimulationEvent, SimulationProcessManager |
| Interaction | InteractableInterface, InteractionComponent, AccessControlComponent |
| Workstations | CyberWorkstation, SOCWorkstation, RedTeamWorkstation, EngineeringWorkstation, GRCWorkstation |
| NPC | AegisNPC, AegisAIController, NPCDialogueComponent |
| World | WorldEventSubsystem, PhysicalSecuritySubsystem, ThreatLevelSubsystem |
| Missions | MissionSubsystem, ObjectiveComponent |
| UI | AegisHUD, TerminalWidget, NetworkTopologyWidget, MissionJournalWidget |
| Cinematics | CinematicDirector, CameraManager |

Content/Aegis groups editor assets by use.

- Maps — MainMenu, Headquarters, City, CorporateCampus, Hospital, Bank, DataCenter
- Blueprints — Player, NPC, Doors, Computers, Vehicles, SecuritySystems
- Characters, Environment, Workstations, Materials, Textures, Animations, Audio and VFX
- AI — BehaviorTrees, Blackboards, Navigation
- UI — MainMenu, HUD, BlueTeam, RedTeam, Engineering, GRC, PurpleTeam
- Cinematics — Sequences, Cameras, Cutscenes

## 5.1–5.2 Ownership and migration

| Existing Python code | Target responsibility |
|---|---|
| core/game_engine.py and core/models.py | GameEngine coordinates GameState, GameClock, TurnManager, CommandBus and EventBus. StateTransaction will coordinate durable changes. |
| network.py | NetworkEngine will own topology and packet decisions. Replace the module with the network package in one change, preserving imports and reference traces. |
| CommandBus and network.audit | DivisionManager routes to BlueTeamEngine, RedTeamEngine, EngineeringEngine and GRCEngine. PurpleTeamEngine coordinates exercise evidence, remediation and retests. |
| core/storage.py | Store provides snapshots and recovery. SaveManager will coordinate persistence. MemoryEngine derives organizational history from confirmed decisions. |
| main.py and campaign rules | MissionEngine evaluates objectives. EconomyEngine accounts for costs. IntelligenceEngine correlates evidence. WorldEngine, NPCEngine and CinematicEngine select organizational consequences, dialogue and scene requests. |

AAegisGameMode governs physical gameplay. AAegisGameState replicates world state. UAegisGameInstance manages application lifetime. AAegisCharacter moves, AAegisPlayerController requests interactions and AAegisPlayerState presents identity and progression. USimulationProcessManager manages the local Python process. USimulationBridgeSubsystem exchanges commands and events asynchronously.

ACyberWorkstation specializes into ASOCWorkstation, ARedTeamWorkstation, AEngineeringWorkstation and AGRCWorkstation. AAegisAIController runs physical behavior. UThreatLevelSubsystem displays both indicators. UMissionSubsystem projects confirmed objectives into the world. ACinematicDirector controls camera sequences. Python remains authoritative for cyber decisions.

## 5.3 Proposed local interface

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Check availability |
| POST | /api/v1/game/new | Create a campaign |
| GET | /api/v1/game/state | Read state |
| POST | /api/v1/game/turn | Advance time |
| POST | /api/v1/commands/execute | Submit a validated action |
| GET | /api/v1/network/topology | Read connectivity |
| GET | /api/v1/network/packets | Read traces |
| GET | /api/v1/incidents | List incidents |
| GET | /api/v1/grc/risks | List risks |
| GET | /api/v1/missions | Read objectives |
| POST | /api/v1/saves | Save progress |
| POST | /api/v1/saves/load | Restore progress |
| WebSocket | /ws/events | Receive committed events |

Every mutation carries command_id and expected_revision. Before integration, define the initial revision for creation, the revision checked during restore and whether explicit turn advancement consumes time independently of actions. Sprint 001 already advances the clock per action.

## 6. Headquarters first

Headquarters hosts command and division management. The SOC handles incidents, the Red laboratory runs authorized synthetic exercises, network operations handles engineering and GRC offices handle audits. Expand later to data center recovery, corporate campus identity and access, hospital continuity, bank fraud investigations and metropolitan travel and events.

The player approaches a workstation, interacts, sits and uses UMG monitors. Station permissions determine tools, commands and objectives. At Engineering, compare topology, terminal and live telemetry side by side. A future acceptance test should restore Syslog through the terminal, confirm packet #0004 reaches SIEM-01 and verify the SOC sees the same result after reconnecting.

## 7–7.1 Threat indicators and NPCs

The supplied example pairs physical heat 1/5 (elevated awareness) with digital heat 2/5 (SOC investigation) for HEIGHTENED READINESS. Keep both inputs independent. Other combinations and their relationship to the existing YELLOW campaign alert remain unspecified.

| NPC | Responsibility |
|---|---|
| Employees | Follow schedules and access permissions, participate in dialogue |
| SOC analysts | Investigate alerts and escalate incidents |
| Engineers | Monitor and repair infrastructure |
| Security guards | Control access and respond to incidents |
| GRC officers | Evaluate audit requirements and approvals |
| Executives | Set business priorities and risk tolerance |
| Simulated adversaries | Generate fictional campaign events |
| Division commanders | Allocate resources and coordinate operations |

Unreal Behavior Trees and Blackboards handle movement and immediate reactions. Python tracks trust, organizational memory, mission consequences and cybersecurity decisions. Scripted dialogue works offline. Optional language models can suggest dialogue but cannot execute commands or change authoritative state.

## 7.2 Future multiplayer

Players send requests to the authoritative UE5 server. It validates each request and forwards authorized cyber actions through the simulation bridge to one Python session per shared game. Python checks permissions, command IDs and revisions against shared cyber state. The server replicates relevant confirmed results to each player.

Potential modes include cooperative SOC operations, synthetic Red versus Blue exercises, joint Purple missions and enterprise crisis management. The initial campaign remains single-player.

Continue with [campaign data and development workflow](00-master-blueprint.md).
