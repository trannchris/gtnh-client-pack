@echo off
rem Prism pre-launch hook. Instance > Settings > Custom commands > Pre-launch command:
rem     cmd /c prelaunch.cmd
rem 1) sync mods/resource packs/shaders  2) apply config-overrides.txt on top of the current configs
cd /d "%INST_MC_DIR%"
"%INST_JAVA%" -jar packwiz-installer-bootstrap.jar https://raw.githubusercontent.com/trannchris/gtnh-client-pack/main/pack.toml
if errorlevel 1 exit /b %errorlevel%
set "PY=python"
where py >nul 2>nul && set "PY=py -3"
%PY% gtnh-overrides\apply_overrides.py gtnh-overrides\config-overrides.txt . --side client
exit /b 0
