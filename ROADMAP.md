# AEGIS-OMEGA OPS | RTX 3050 development roadmap

**Codex starts with S006 on the RTX 3050 PC.** Verify hardware and the Python baseline, then build the local simulation bridge. Follow the revised sprint order below. The original 120-day schedule at the end preserves the planning baseline. Dates and performance figures are targets subject to measurements.

## Current build and reuse

S001–S005 delivered the Silent Breach incident, synthetic network, four division workflows, Purple recovery drill, SQLite history, replay, JSON checkpoints and browser city. The previous PC passed 47 tests including the optional Node navigation harness. Full M01–M08 progression remains open.

The [Port Meridian preview](documentation/PORT_MERIDIAN.md) has four playable operators, 12 contacts and nine enterable locations. Reuse its missions, dialogue, building layout, interface designs and regression tests. The [3D assets](assets/port-meridian) comprise 25 individual static GLBs and a combined scene. The browser draws separate Canvas art. Unreal import, collision, rigs, animations, materials and navigation are pending. No Unreal project or FastAPI bridge has been built yet.

## First session on the new PC

1. Open the cloned omega repository in PyCharm. Read [AGENTS.md](AGENTS.md), [current state](project-memory/CURRENT_STATE.md), [handoff](project-memory/HANDOFF.md) and [next tasks](project-memory/NEXT_TASKS.md). Inspect Git status, existing code and tests. Preserve unrelated work.
2. Record Windows version, exact CPU and cores, RAM, free SSD space, laptop or desktop model, GPU, dedicated VRAM and driver. Use Task Manager and, when available, `nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv`. Confirm Unreal uses the NVIDIA GPU. Never infer VRAM from the model name.
3. Follow [Windows setup](README.md) with Python 3.12, PyCharm, Codex, Git and Git LFS. Run `.\scripts\verify.ps1`. Record passed, skipped and failed tests. Launch `.\.venv\Scripts\python.exe -m simulation.preview --drill` and verify a recovery choice survives restart. Keep saves, credentials and virtual environments outside Git.
4. Inventory Epic Games Launcher, UE5, Visual Studio with Game development with C++, compatible MSVC and Windows SDK, Blender and NVIDIA drivers. Check the selected UE release's toolchain requirements before choosing VS 2022 or 2026. Record exact versions. Configure Git LFS for large Unreal assets before committing them.
5. Inspect `assets/port-meridian/port-meridian.glb` in Blender. Verify meter scale, orientation, materials, door clearance and character proportions. Inspect HQ and one operator separately. Preserve the originals.
6. Deliver S006 against the Python harness. Start S007 with a clean C++ build and a measured third-person test map. Keep simulation tests runnable without Unreal.

At every sprint, define observable acceptance criteria, test the feature, run regressions and Ruff, then perform relevant Unreal builds and playtests. Record actual results, measurements and limitations in project memory. Commit focused changes.

## Revised sprint sequence

| Sprint | Work | Acceptance check |
|---|---|---|
| S001–S005 | Existing Python and city preview | Reproduce the reference incident, HQ-05 and save recovery on the new PC. |
| S006 | Hardware baseline, versioned FastAPI commands and WebSocket events | Demonstrate a committed action, duplicate and stale rejection, reconnect and exact state recovery. |
| S007 | Generate UE5 C++ project under game-client and add third-person character | Compile editor and game targets. Walk, sprint, rotate camera and interact with a door. |
| S008 | City blockout and headquarters | Import the layout, set scale and collision, enter HQ and reach the SOC without clipping. |
| S009 | NPC navigation, perception and dialogue | Morgan and Chen navigate, follow schedules and react to mission state offline. |
| S010 | Functional workstations and Python–Unreal integration | Complete the Alpha 3D 0.1 checklist before expanding the city. |
| S011 | One drivable vehicle | Enter, drive, brake, reverse and exit with camera, suspension, collisions and sound. |
| S012 | NPC memory and environmental reactions | Restore relationships, duty schedules and separate threat indicators across a save. |
| S013 | Campaign expansion, audio and cinematics | Play branching missions with measurable consequences and skippable transitions. Test interruption recovery. |
| S014 | Performance, reliability and security | Profile packaged builds, validate inputs and local permissions, test corrupt saves and bridge restarts. |
| S015 | Windows release candidate | Install on a clean Windows PC, finish the campaign, exit and resume without editor dependencies. |

## Alpha 3D 0.1 acceptance checklist

- [ ] Launch locally, select an operator and take third-person control.
- [ ] Walk and run outside HQ, enter, explore the operations floor and exit through working doors.
- [ ] Meet Commander Morgan, receive the briefing and speak with Engineer Chen.
- [ ] Sit at a workstation, shift input to its monitors and return to walking afterward.
- [ ] Inspect #0003 (PostgreSQL blocked), #0004 (Syslog dropped despite permission) and #0005 (DNS blocked). Preserve the ACL rules and VLANs in AGENTS.md.
- [ ] Restore Syslog. Verify #0004 becomes PERMITTED, the SOC receives the event and Chen responds exactly once.
- [ ] Validate controls, contain WS-07, complete the audit and see the physical response.
- [ ] Save, exit, relaunch and restore the operator, location, objective, NPC context and cyber revision. Check for duplicate rewards.

## Technology and ownership

| Tool or language | Responsibility |
|---|---|
| UE5 C++ | Physical world authority, input, character and vehicle movement, physics, access checks, bridge, session and process lifecycle. |
| Blueprints and UMG | Doors, elevators, interactions, animations, mission presentation, monitors, HUD and scripted scenes. |
| Python 3.12 and Pydantic | Authoritative cyber rules, networks, intelligence, risk, budgeting, progression, organizational memory and dialogue decisions. |
| SQLite, SQL and JSON | Transactions, event history, portable checkpoints, fixtures, dialogue, scenarios and versioned contracts. |
| Existing JavaScript and Canvas | Lightweight browser reference and navigation tests. Keep simulation independent of browser and editor runtimes. |
| C# and HLSL | C# for Unreal build and target rules. Custom shaders only when materials and profiling justify them. |
| Blender and licensed Fab content | Original geometry, rigging, collision and materials. Record provenance and distribution rights. |
| Optional production tools | Evaluate MetaHuman for key characters, Substance 3D Painter for materials, Higgsfield for original promotional content and DaVinci Resolve for editing. |

### S006 bridge contract

Use the [target architecture](documentation/TARGET_ARCHITECTURE.md) for endpoints and class layout. Keep [existing simulation rules](documentation/ARCHITECTURE.md) in Python. A managed local process serves `http://127.0.0.1:8765/api/v1` and `ws://127.0.0.1:8765/ws/events`. Expose health checks, bind to loopback, authenticate sessions and restrict actions to explicit synthetic command registries.

1. A physical interaction passes Unreal access checks. USimulationBridgeSubsystem submits an asynchronous command with session identity, unique command ID and expected revision. Keep process startup, HTTP and simulation work off the game and render threads.
2. Python checks permissions, input, revision and duplicates. Apply the action once, record the immutable event, commit SQLite, atomically replace the portable autosave and publish the confirmed event. Avoid advancing time twice for one action.
3. Unreal applies confirmed HUD, audio, NPC and world changes once per revision. On reconnect, fetch authoritative state and reconcile gaps before resuming the stream. Test timeout, unavailable service, interrupted autosave and retry after a lost response.
4. Coordinate the Unreal physical save with a Python campaign identifier and revision. Today field progress is in SQLite and excluded from portable cyber JSON. Test both halves together before claiming full restore.
5. Package Python separately from Unreal Editor scripting. Start it with the game, wait for readiness, handle failure and shut it down cleanly. Keep single-player scope through V1.0.

## World and gameplay direction

Aim for GTA VI-inspired environmental reactivity with original characters, places and assets. Build HQ first. A later hospital incident should begin with a call at home, continue through travel, security and a briefing, and end with operational decisions that affect service continuity, morale, trust and executive confidence.

- **Player.** Reuse Imani Diallo, Leo Santos, Aya Kim and Sam Okoro as visual references. Permissions are currently shared. Use Enhanced Input, Character Movement, Animation Blueprints and Control Rig. Add crouch, jump, sitting, clothing, customization, phone, inventory, elevators and vehicle transitions progressively. Evaluate Motion Matching after profiling.
- **Workstations.** Build three UMG monitors for topology, the simulated terminal or SIEM, and live alerts with risk and mission context. Support role-specific tools, synthetic queries, evidence collection, change management and executive decisions. Evaluate Common UI for controller navigation.
- **NPCs.** Assign identities, responsibilities, access, schedules, personality, objectives, relationships, trust and memory. Use NavMesh, Behavior Trees, Blackboards and AI Perception for movement and immediate reactions. Evaluate StateTree for shifts and Mass Entity later for crowds. Python tracks lasting consequences. Keep scripted dialogue offline. Optional AI may suggest dialogue only.
- **Threat response.** Track physical and digital heat separately. The example of physical 1/5 and digital 2/5 gives heightened readiness. Test a guard reaction and a SOC escalation independently before defining other combinations.
- **Vehicles.** Begin with one Chaos Vehicles car. Later add personal, corporate, emergency, security, ambulance and delivery fleets, traffic and pedestrian interactions.
- **Presentation.** Use Sequencer for briefings, MetaSounds for spatial audio and Niagara for weather and effects. Add day/night, rain, street lighting, intersections, traffic lights, parking, accessible interiors, public transport and emergencies as performance permits.

| Proposed district | Places and playable purpose |
|---|---|
| Aegis | HQ, SOC, Red Lab, Network Operations and Governance offices for all four divisions and Purple coordination |
| Financial | Banks, insurers and financial investigations |
| Technology | Data center, cloud providers, corporate campus and startups |
| Medical | Hospital, clinics and research facilities for service continuity |
| Government | Regulators, administration and emergency coordination |
| Residential | Apartments, daily routines and off-duty calls |
| Industrial | Energy, logistics and manufacturing resilience |
| Commercial | Offices, hotels, shops and restaurants |
| Waterfront | Harbor, transport and maritime infrastructure |

## RTX 3050 performance plan

Treat 1080p and 30–60 FPS as benchmark goals. Prefer 32 GB RAM, a modern six- to eight-core CPU, Windows 11 and 1–2 TB internal NVMe storage. Use the external 2 TB drive for backups and archives if available. Compare the PC with [Epic's requirements](https://dev.epicgames.com/documentation/unreal-engine/hardware-and-software-specifications-for-unreal-engine) and the [NVIDIA desktop variants](https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/rtx-3050/). Use the actual laptop specifications for mobile GPUs.

Start with 1K–2K textures, medium shadows, screen-space reflections, hardware ray tracing and Lumen off, and restrained weather. Test 10 then 20 nearby NPCs. Profile Nanite selectively, evaluate DLSS Super Resolution when supported and compare lighting with [Epic's Lumen guidance](https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine). Introduce World Partition and HLOD when district streaming becomes necessary.

Use Unreal Insights and GPU profiling on the same exterior walk, busy SOC and workstation sequence. Record resolution, settings, driver, build type, frame time, slow frames, VRAM, RAM, loading and shader compilation. Compare 33.3 ms per frame for 30 FPS with 16.7 ms for 60 FPS. Change one setting at a time. If memory is tight, reduce texture sizes, visible districts and crowd density first. Repeat in a packaged build.

## Original 120-day planning baseline

The following phases and dates are historical estimates. Use the revised sequence above when sprint numbers differ.

| Phase | Milestones | Gate |
|---|---|---|
| Foundation | Repository, PyCharm, Python environment, dependencies, constitution, Sprint 001 | Local game works. Verify full dependency set on Python 3.12. |
| Simulation | Network, CLI, Blue, Red, Engineering, GRC, Purple, persistence | Initial actions and saves verified. Purple and deeper simulation remain. |
| Integration | FastAPI, WebSockets, contracts, GUI | Replay a committed action through a reconnecting client. |
| Unreal | C++ project, movement, headquarters, workstations, bridge, NPCs, threat system | Measure hardware performance and demonstrate a world reaction. |
| Release | Progression, cinematics, regression, performance, Windows packaging, playable release | Install on a clean PC, finish the campaign, exit and resume. |

V0.1 terminal → V0.2 operations UI → V0.3 headquarters → V1.0 Windows campaign. Expanded city and multiplayer belong to V2.0.

### Original sprint schedule

Days are relative targets. S001–S005 mechanics are implemented for the first incident. Full campaign progression remains open.

The [Port Meridian preview](documentation/PORT_MERIDIAN.md) brings forward local player, NPC and building exploration. Its Canvas runtime and static GLB assets leave the Unreal milestones open.

| Sprint | Days | Phase | Deliverable |
|---|---|---|---|
| S001 | 1–7 | Foundation | Repository and working simulation core |
| S002 | 8–14 | Python simulation | Network simulator and Cisco-style CLI |
| S003 | 15–20 | Python simulation | State transactions, persistence and world events |
| S004 | 21–25 | Divisions | Blue and Red engines |
| S005 | 26–30 | Divisions | Engineering, GRC and Purple coordination |
| S006 | 31–37 | API and prototype | FastAPI and WebSocket bridge |
| S007 | 38–45 | API and prototype | Playable graphical prototype |
| S008 | 46–55 | Unreal headquarters | Unreal project and player controller |
| S009 | 56–65 | Unreal headquarters | Navigable 3D headquarters |
| S010 | 66–75 | 3D cyber gameplay | Interactive technical workstations |
| S011 | 76–85 | 3D cyber gameplay | Complete Python–Unreal integration |
| S012 | 86–95 | World reactivity | NPCs and reactive world |
| S013 | 96–105 | World reactivity | Campaigns, audio and cinematics |
| S014 | 106–112 | Testing and release | Performance and security tests |
| S015 | 113–120 | Testing and release | Windows packaging and release candidate |

| Target | Edition | Playable outcome |
|---|---|---|
| Day 30 | V0.1 Technical | Complete terminal campaign |
| Day 45 | V0.2 Operations | Graphical interface and complete simulation API |
| Day 85 | V0.3 Immersive | 3D headquarters with functional workstations |
| Day 120 | V1.0 Campaign | Standalone Windows campaign with missions, NPCs, persistence and cinematics, subject to release checks |
| Future | V2.0 Open World | Larger city, vehicles, corporate environments, advanced world events and multiplayer |
