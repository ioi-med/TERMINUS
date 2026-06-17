@echo off
chcp 65001 >nul
set PYTHONUTF8=1
:: Lance TERMINUS dans le dossier courant
python "%~dp0main.py" %*
