@echo off
rem Double-click to play. The first start gets everything ready.
cd /d "%~dp0"
if not exist ".godot\imported" call "%~dp0plunk.cmd" setup || (pause & exit /b 1)
call "%~dp0plunk.cmd" play || pause
