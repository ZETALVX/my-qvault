@echo off
where pyw >nul 2>nul
if errorlevel 1 goto fallback
start "" pyw -3 "%~dp0MY-QVAULT.pyw"
exit /b
:fallback
where pythonw >nul 2>nul
if errorlevel 1 goto missing
start "" pythonw "%~dp0MY-QVAULT.pyw"
exit /b
:missing
echo Install Python 3 with Tcl/Tk from python.org, then reopen this file.
pause
