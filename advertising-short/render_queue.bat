@echo off
rem Laptop render queue (wait-on-change version). Each line of queue.txt: script FA FB (global frames, 1080x1920).
rem Runs every line once, then sleeps and re-runs only when queue.txt changes. Finished frames are skipped (resumable).
rem Stop: create queue_done.flag here, or end the cmd.exe running this file. Log: render_log.txt
cd /d "%~dp0"
if "%BLENDER%"=="" set BLENDER=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe
set GPU=OPTIX
if "%RES%"=="" set RES=100
if "%SPP%"=="" set SPP=16
set ONLY=
set OUT=
if exist queue.last del queue.last
:loop
if exist queue_done.flag goto :eof
fc /b queue.txt queue.last >nul 2>&1
if not errorlevel 1 (timeout /t 60 >nul & goto loop)
copy /y queue.txt queue.last >nul
for /f "usebackq tokens=1,2,3" %%a in ("queue.last") do call :one %%a %%b %%c
goto loop
:one
echo START %1 %2-%3 %date% %time% >> render_log.txt
set FA=%2
set FB=%3
"%BLENDER%" -b -P %1 >> render_log.txt 2>&1
goto :eof
