# 120-day target • review at each gate
The 31 milestones below track scope. Sprint 001 covers initial mechanics only.

| Phase | Milestones | Gate |
|---|---|---|
| Foundation | Repository, PyCharm, Python environment, dependencies, constitution, Sprint 001 | Local game works. Verify full dependency set on Python 3.12. |
| Simulation | Network, CLI, Blue, Red, Engineering, GRC, Purple, persistence | Initial actions and saves verified. Purple and deeper simulation remain. |
| Integration | FastAPI, WebSockets, contracts, GUI | Replay a committed action through a reconnecting client. |
| Unreal | C++ project, movement, headquarters, workstations, bridge, NPCs, threat system | Measure hardware performance and demonstrate a world reaction. |
| Release | Progression, cinematics, regression, performance, Windows packaging, playable release | Install on a clean PC, finish the campaign, exit and resume. |

V0.1 terminal → V0.2 operations UI → V0.3 headquarters → V1.0 Windows campaign. Expanded city and multiplayer belong to V2.0.

## Sprint schedule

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
