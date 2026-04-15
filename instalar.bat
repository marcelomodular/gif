@echo off
setlocal enabledelayedexpansion
title GIF Animator PRO - Instalador
echo.
echo ==========================================
echo   GIF Animator PRO - Instalador
echo ==========================================
echo.
echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 goto NOPYTHON
for /f "tokens=*" %%v in ('python --version 2^>^&1') do set PYVER=%%v
echo   OK: !PYVER! encontrado!
goto CHECKPIP
:NOPYTHON
echo   ERRO: Python nao encontrado!
echo   Instale em: https://www.python.org/downloads/
pause
start https://www.python.org/downloads/
goto END
:CHECKPIP
echo.
echo [2/5] Verificando pip...
pip --version >nul 2>&1
if errorlevel 1 python -m ensurepip --upgrade >nul 2>&1
echo   OK: pip disponivel!
echo.
echo [3/5] Instalando Flask e flask-cors...
pip install flask flask-cors --quiet --disable-pip-version-check
if errorlevel 1 goto NOFLASK
echo   OK: Flask e flask-cors instalados!
goto CHECKFFMPEG
:NOFLASK
echo   ERRO: Falha ao instalar Flask!
echo   Tente: pip install flask flask-cors
goto END
:CHECKFFMPEG
echo.
echo [4/5] Verificando FFmpeg...
where ffmpeg >nul 2>&1
if errorlevel 1 goto NOFFMPEG
echo   OK: FFmpeg encontrado!
goto SHORTCUT
:NOFFMPEG
echo   AVISO: FFmpeg nao encontrado no PATH!
echo   OPCAO A: winget install Gyan.FFmpeg
echo   OPCAO B: https://www.gyan.dev/ffmpeg/builds/
echo.
set /p INST_FF=Instalar via winget agora? (S/N): 
if /i "!INST_FF!"=="S" winget install Gyan.FFmpeg --accept-package-agreements --accept-source-agreements
if /i "!INST_FF!"=="N" start https://www.gyan.dev/ffmpeg/builds/
:SHORTCUT
echo.
echo [5/5] Criando atalho na Area de Trabalho...
set "TARGET=%~dp0iniciar.bat"
set "WDIR=%~dp0"
set "SHORTCUT=%USERPROFILE%\Desktop\GIF Animator PRO.lnk"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws=New-Object -ComObject WScript.Shell; $s=$ws.CreateShortcut('%SHORTCUT%'); $s.TargetPath='%TARGET%'; $s.WorkingDirectory='%WDIR%'; $s.Description='GIF Animator PRO'; $s.IconLocation='shell32.dll,41'; $s.Save()"
if exist "%SHORTCUT%" (echo   OK: Atalho criado na Area de Trabalho!) else (echo   AVISO: Atalho nao criado.)
echo.
echo ==========================================
echo   INSTALACAO CONCLUIDA!
echo   Atalho: Area de Trabalho
echo   Manual: execute iniciar.bat nesta pasta
echo ==========================================
echo.
set /p LAUNCH=Iniciar o programa agora? (S/N): 
if /i "!LAUNCH!"=="S" start "" "%~dp0iniciar.bat"
:END
endlocal
pause
