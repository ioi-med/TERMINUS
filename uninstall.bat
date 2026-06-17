@echo off
setlocal enabledelayedexpansion

set "TERMINUS_DIR=%~dp0"
set "TERMINUS_DIR=%TERMINUS_DIR:~0,-1%"

echo ===================================================
echo   Desinstallation de TERMINUS
echo ===================================================

echo.
echo [INFO] Desinstallation des dependances Python...
:: Try with python then py
python -m pip uninstall -r "%~dp0requirements.txt" -y >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    py -m pip uninstall -r "%~dp0requirements.txt" -y >nul 2>&1
)
echo [OK] Dependances supprimees (Python est conserve).

echo.
echo [INFO] Nettoyage de la variable d'environnement PATH...
powershell -Command "$p = [Environment]::GetEnvironmentVariable('Path', 'User'); $paths = $p -split ';'; $newPaths = $paths | Where-Object { $_ -ne '%TERMINUS_DIR%' -and $_ -ne '' }; $newPath = $newPaths -join ';'; [Environment]::SetEnvironmentVariable('Path', $newPath, 'User');"
echo [OK] Variable PATH nettoyee.

echo.
echo [INFO] Le dossier sera supprime dans quelques secondes...
echo ===================================================
echo [OK] Desinstallation terminee. Le terminal va se fermer.
echo ===================================================
ping 127.0.0.1 -n 4 >nul

start /min cmd /c "ping 127.0.0.1 -n 3 >nul & rmdir /s /q "%TERMINUS_DIR%""
exit
