@echo off
setlocal enabledelayedexpansion

echo ===================================================
echo   Installation complete de TERMINUS (Agent IA Local)
echo ===================================================
echo.

:: 1. Verifier Python
set "PYTHON_CMD=python"
python --version >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo [OK] Python est deja installe.
    goto :install_deps
)

py --version >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo [OK] Python (py launcher) est deja installe.
    set "PYTHON_CMD=py"
    goto :install_deps
)

echo [INFO] Python n'est pas installe ou n'est pas dans le PATH.
echo Telechargement de Python en cours (cela peut prendre quelques minutes)...
set PYTHON_URL=https://www.python.org/ftp/python/3.11.9/python-3.11.9-amd64.exe
set PYTHON_EXE=%~dp0python_installer.exe

:: Telechargement avec curl (inclus dans Windows 10+)
curl -L -o "%PYTHON_EXE%" "%PYTHON_URL%"
if %ERRORLEVEL% NEQ 0 (
    echo [ERREUR] Echec du telechargement de Python. Veuillez verifier votre connexion internet.
    pause
    exit /b 1
)

echo [INFO] Telechargement termine. Installation de Python...

set max_retries_py=2
set retry_count_py=0

:retry_python
"%PYTHON_EXE%" /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
if %ERRORLEVEL% NEQ 0 (
    set /a retry_count_py+=1
    if !retry_count_py! GEQ %max_retries_py% (
        echo [ERREUR CRITIQUE] L'installation de Python a echoue apres plusieurs tentatives. 
        echo Code d'erreur de l'installateur : %ERRORLEVEL%
        echo Verifiez que vous avez l'espace disque necessaire et les droits d'administration.
        pause
        exit /b 1
    )
    echo [ATTENTION] Echec de l'installation de Python. Nouvelle tentative dans 3 secondes...
    timeout /t 3 >nul
    goto retry_python
)

echo [OK] Python a ete installe avec succes.
:: Nettoyage de l'installateur
del "%PYTHON_EXE%"

:: Utiliser py launcher pour la suite (installé dans C:\Windows)
set "PYTHON_CMD=py"

:install_deps
echo.
echo ===================================================
echo Installation des dependances (rich, psutil, Pillow)...
echo ===================================================

set max_retries_pip=3
set retry_count_pip=0

:retry_pip
!PYTHON_CMD! -m pip install -r "%~dp0requirements.txt"
if %ERRORLEVEL% NEQ 0 (
    set /a retry_count_pip+=1
    if !retry_count_pip! GEQ %max_retries_pip% (
        echo [ERREUR CRITIQUE] L'installation des dependances a echoue apres plusieurs tentatives.
        echo Detail de l'erreur ci-dessus. Verifiez votre connexion internet.
        pause
        exit /b 1
    )
    echo [ATTENTION] Echec de l'installation des dependances. Nouvelle tentative dans 3 secondes...
    timeout /t 3 >nul
    goto retry_pip
)
echo [OK] Dependances installees avec succes.

:: 3. Ajouter au PATH
echo.
echo ===================================================
echo Configuration du PATH Windows pour la commande "tms"...
echo ===================================================
set TERMINUS_DIR=%~dp0
set TERMINUS_DIR=!TERMINUS_DIR:~0,-1!

powershell -Command "$p = [Environment]::GetEnvironmentVariable('Path', 'User'); if ($p -notmatch [regex]::Escape('%TERMINUS_DIR%')) { [Environment]::SetEnvironmentVariable('Path', $p + ';' + '%TERMINUS_DIR%', 'User'); Write-Output 'Chemin ajoute avec succes.' } else { Write-Output 'Le chemin est deja configure.' }"

echo.
echo ===================================================
echo   TERMINUS est installe avec succes !
echo ===================================================
echo.
echo   [!] TRES IMPORTANT : Si Python vient d'etre installe, 
echo       fermez ce terminal et ouvrez-en un NOUVEAU pour que 
echo       les changements de PATH soient pris en compte par Windows.
echo.
echo   Ensuite, tapez simplement "tms" dans n'importe 
echo   quel dossier pour lancer l'agent !
echo ===================================================
pause
