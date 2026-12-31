@echo off
rem The team command, for PowerShell and cmd. See tools/team.py.
setlocal
for %%P in (py.exe python.exe python3.exe) do (
	%%P -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>&1 && (
		%%P "%~dp0tools\team.py" %*
		goto :done
	)
)
echo Python 3.9 or newer is missing. Run: winget install Python.Python.3.12 1>&2
exit /b 1
:done
exit /b %errorlevel%
