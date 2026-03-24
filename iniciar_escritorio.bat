@echo off
REM Launcher para ESCRITORIO - Sistema de Dispensacion Biometrica CEFA
REM Configura UTF-8 para evitar problemas de codificacion con emojis en Windows

chcp 65001 >nul 2>&1
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1

cd /d "%~dp0"
python main.py %*
pause
