@echo off
title GIF Animator PRO - Servidor

cd /d "%~dp0"

echo.
echo ==========================================
echo   GIF Animator PRO - Python + FFmpeg
echo   Servidor em: http://localhost:5000
echo   Pressione CTRL+C para encerrar
echo ==========================================
echo.

timeout /t 2 /nobreak >nul
start "" "%~dp0index.html"

python "%~dp0server.py"

echo.
echo Servidor encerrado.
pause