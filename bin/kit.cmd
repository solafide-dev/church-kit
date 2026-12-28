@echo off
rem ChurchKit's command on Windows, with nothing on the path: bin\kit next
setlocal
set "HERE=%~dp0.."
set "SEEN="
if exist "%HERE%\.venv\uv-was-here" set /p SEEN=<"%HERE%\.venv\uv-was-here"
set "UV_FOUND="
for %%U in (uv.exe) do set "UV_FOUND=%%~$PATH:U"
if not defined UV_FOUND for %%U in ("%SEEN%" "%USERPROFILE%\.local\bin\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%HERE%\..\uv.exe" "%HERE%\..\uv\uv.exe" "%HERE%\..\bin\uv.exe") do if not defined UV_FOUND if exist %%U set "UV_FOUND=%%~U"
if defined UV_FOUND (
  "%UV_FOUND%" run --project "%HERE%" kit %*
  exit /b
)
if exist "%HERE%\.venv\Scripts\python.exe" (
  set "PYTHONPATH=%HERE%;%PYTHONPATH%"
  "%HERE%\.venv\Scripts\python.exe" -m kit %*
  exit /b
)
echo ChurchKit needs uv, and it is not on this machine. Install it, and run the same command again: winget install astral-sh.uv 1>&2
exit /b 127
