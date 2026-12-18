# AEGIS-OMEGA OPS

## First launch on a new Windows PC

Install Python 3.12 with the Windows Python launcher. In PowerShell, open the repository folder and run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m simulation.preview
```

After setup, double-click **Play Aegis.cmd**. For a minimal play-only installation, install `rich` and `pydantic>=2.10,<3` in the virtual environment. Node is optional for the navigation test. Use `.\scripts\verify.ps1` for development checks.

The current game runs in a local browser. Open `assets/port-meridian/port-meridian.glb` in a glTF viewer or import it into Blender to inspect the static 3D city. The Unreal project is still planned. Campaign saves and virtual environments stay local.
## Sprint 005 • Joint recovery drill

Double-click **Play Aegis.cmd** and press **D** for a new practice run at HQ-05, or run `.\.venv\Scripts\python.exe -m simulation.preview --drill`. Practice starts on the operations desk after containment with one alert filed. It becomes the latest run. Press C in the launcher to return to a specific earlier campaign.

In normal play, restore monitoring, validate the controls and isolate WS-07. Choose **Open joint review** before submitting the standard audit. Use the operations desk throughout or visit the city workstations in order.

| Location | Decision | Command |
|---|---|---|
| Headquarters | Start the drill | `purple review` |
| Data Center | Pick a fast local backup or a more recent replica | `engineering restore local` or `engineering restore replica` |
| Governance Offices | Accept risk up to 12/20 or fund mitigation | `grc accept` or `grc mitigate` |
| Headquarters | Verify controls and seal the report | `purple retest` |
| Governance Offices | Close the incident | `grc audit` |

Use `show risks` and `show coverage` to inspect R-05 and the joint scorecard. A recovery point miss stays visible after acceptance. Exercise times are simulated estimates. No real backup files are read.

## Port Meridian • Local city preview

Double-click **Play Aegis.cmd** and press N to start or R to resume. Keep the console open. Alternatively, run `.\.venv\Scripts\python.exe -m simulation.preview`. The browser opens the city. Choose an operator and click a building in the directory or on the map. The character walks to its entrance and enters automatically. WASD or arrow keys move manually, Shift runs and E interacts near a marker.

Speak to each site's lead, answer the field question and visit the workstation. Click **Return to city** to exit. Open **Operations desk** for the full Silent Breach campaign. The **Explore Port Meridian** link takes you back to your current location. Switch between four single-player avatars without resetting the campaign.

Visits, conversations, selected operator and checks are saved immediately in the run's SQLite database. Resume the same run for field progress. JSON checkpoints and recovery copies restore the cyber campaign only. A fresh copy starts a fresh city tour. Stop the local server with Ctrl+C.

See the [world guide](documentation/PORT_MERIDIAN.md) for all nine locations, testing and model assets.

## Sprint 004 • The Silent Breach

After restoring Syslog, scroll to the Blue and Red desks. Use **Inspect alerts** and file #0003 on the first turn after recovery to meet the P1 target. File #0005 next. You can still arrange the optional handover before isolation. Choose **Database first** or **DNS first** to request a synthetic HQ-04 exercise, then run it from the mission panel. The report freezes control results, detection coverage, evidence and response timing at submission. Quick validation skips the detailed report.

Terminal equivalents are `show alerts`, `blue collect 0003`, `blue collect 0005`, `show evidence`, `red plan database` or `red plan dns`, `red exercise` and `show exercise`. Read-only commands take no time. Each filing and planning action takes one turn. Running the exercise costs five credits.

Press C in the launcher or run `.\.venv\Scripts\python.exe -m simulation.preview --choose` to select a campaign. Enter resumes it. M opens a copy of the manual checkpoint. R recovers the highest valid revision from SQLite or JSON in a new folder.

Restore Syslog by 08:30 to avoid an escalation in the timeline. Each accepted action takes 15 game minutes. Inspection is free. After delivery resumes, choose whether to investigate both denied requests and prepare a spare desk. A handover costs 5 credits and prevents the two-point morale loss during isolation. Use `show journal` and `show timeline` in either interface.

Double-click **Play Aegis.cmd**. Press N for a new incident or R to resume the most recently updated SQLite campaign. Leave the console open while playing. Ctrl+C shuts down the local preview. The printed address works in a browser on the same PC.

From PowerShell use `.\.venv\Scripts\python.exe -m simulation.preview` and add `--resume` to continue. Select packet #0004, compare queueing with access-lists and submit your diagnosis. Follow the changing brief through the audit. Commands autosave successful actions. Type `save` for a manual checkpoint. Use the terminal menu to pick a specific campaign or restore a checkpoint.

### Terminal edition

From the repository root in PowerShell, run `.\.venv\Scripts\python.exe -m simulation.main`. With the environment activated, use `python -m simulation.main`.

For a fresh setup, create the environment with `py -3.12 -m venv .venv` and install with `.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt`. Offline play requires only Rich and Pydantic 2. Run `.\scripts\verify.ps1` for tests and lint.

Choose New Game. Compare `show packets` against `show access-lists` and `show policy-map`. Explain why a permitted packet went missing. Use `help` for actions and prices. Collect evidence before isolating the workstation. Restore telemetry and run the audit. Green means success.

Use `save` for a checkpoint and `menu` to leave. Continue opens a numbered run. Press Enter to resume SQLite, or enter manual or auto to branch from JSON. Keep the whole saves/run-* folder for backups.

See [architecture](documentation/ARCHITECTURE.md), [roadmap](ROADMAP.md), [engineering rules](AGENTS.md) and [handoff](project-memory/HANDOFF.md).
