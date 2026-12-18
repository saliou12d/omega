@echo off
cd /d "%~dp0"
echo AEGIS-OMEGA OPS  /  THE SILENT BREACH
echo Keep this window open while playing. Press Ctrl+C to stop.
choice /C NRCD /M "New game [N], resume latest [R], choose or recover [C], practice HQ-05 [D]"
if errorlevel 4 (
    ".venv\Scripts\python.exe" -m simulation.preview --drill
) else if errorlevel 3 (
    ".venv\Scripts\python.exe" -m simulation.preview --choose
) else if errorlevel 2 (
    ".venv\Scripts\python.exe" -m simulation.preview --resume
) else (
    ".venv\Scripts\python.exe" -m simulation.preview
)
if errorlevel 1 pause
