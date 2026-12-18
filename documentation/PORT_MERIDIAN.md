# Port Meridian field guide

This single-player preview uses a compact nine-block city. HQ also hosts Purple Team coordination. Each site has one playable interior, a lead contact, a field question and a workstation linked to current campaign data.

| Site | Contacts | Station |
|---|---|---|
| Corporate campus | Lena Park, Jon Vega | Employee access and interface status |
| Security operations center | Nia Bello | SOC inbox |
| Data center | Idris Holt | Queue diagnostics |
| Red Team laboratory | Commander Reyes, Echo (synthetic projection) | Exercise scope and report |
| Aegis headquarters | Commander Morgan, Dara Silva | Incident journal |
| Network operations center | Engineer Chen | Syslog policy |
| Meridian Hospital | Dr Mira Kone | Recovery timeline |
| Governance offices | Sofia Marin | Audit findings |
| Harbor Bank | Director Bennett | Evidence file |

Imani Diallo, Leo Santos, Aya Kim and Sam Okoro share the local operator permission set and progress. Their professions are character profiles. Talk to Chen before and after restoring Syslog to hear the network response change. At the campus, isolation with and without a handover produces different staff reactions.

## Runtime and assets

Python owns the field log and decisions. The browser uses a small local JavaScript Canvas renderer because smooth movement, keyboard input and route following need to run between HTTP requests. It uses no remote dependencies or build step. The browser handles visual positioning. Python checks the current site, contact, prerequisites and field revision. Positions reset to a nearby marker after transitions. Walking takes no campaign time. Field actions are independent of cyber scoring.

Run `python -m tools.build_city` from the repository root to regenerate assets/port-meridian. The 25 individual GLBs and combined port-meridian.glb are original, static, meter-scale glTF 2.0 models with Y up. Parts are grouped with named limb pivots. A ground-floor doorway and desk are modeled at each site. Upper stories are architectural shells. These are preparation assets for later import. Unreal project setup, rigging, collision assets, navigation meshes and engine-specific asset validation remain future work.

Run scripts/verify.ps1 for Python tests and lint. With Node installed, pytest also executes harness/city.cjs against the live navigation code using simulated canvas calls. The harness tests route reachability and interactions without a browser renderer. It skips when Node is absent. GLB tests check binary layout, normals, mesh references, scene hierarchy and generator reproducibility.
