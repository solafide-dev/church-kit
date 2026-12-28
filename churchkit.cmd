@echo off
rem ChurchKit's one command on Windows: churchkit next
setlocal
set "HERE=%~dp0."
set "OWN=%HERE%\work\_kit\uv"
set "SEEN="
set "EXTRAS="
if exist "%HERE%\.venv\uv-was-here" set /p SEEN=<"%HERE%\.venv\uv-was-here"
if exist "%HERE%\.venv\kit-extras" set /p EXTRAS=<"%HERE%\.venv\kit-extras"
set "UV_FOUND="
for %%U in (uv.exe) do set "UV_FOUND=%%~$PATH:U"
if not defined UV_FOUND for %%U in ("%SEEN%" "%OWN%\uv.exe" "%USERPROFILE%\.local\bin\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%HERE%\..\uv.exe" "%HERE%\..\uv\uv.exe" "%HERE%\..\bin\uv.exe") do if not defined UV_FOUND if exist %%U set "UV_FOUND=%%~U"
if defined UV_FOUND goto run
if exist "%HERE%\.venv\Scripts\python.exe" goto python
echo ChurchKit is getting what it runs on (uv, from astral.sh). This happens once. 1>&2
set "UV_UNMANAGED_INSTALL=%OWN%"
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://astral.sh/uv/install.ps1 | iex" >nul 2>&1
set "UV_UNMANAGED_INSTALL="
if exist "%OWN%\uv.exe" set "UV_FOUND=%OWN%\uv.exe"
if defined UV_FOUND goto run
echo That did not work: this machine could not get uv from astral.sh. Install uv another way (https://docs.astral.sh/uv/getting-started/installation/), and run the same command again. 1>&2
exit /b 127
:run
"%UV_FOUND%" run -q --project "%HERE%" %EXTRAS% kit %*
exit /b
:python
set "PYTHONPATH=%HERE%;%PYTHONPATH%"
"%HERE%\.venv\Scripts\python.exe" -m kit %*
exit /b
