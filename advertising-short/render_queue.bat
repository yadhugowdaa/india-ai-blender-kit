@echo off
rem Laptop render queue. Each line of queue.txt: script FA FB   (global frame numbers, 1080x1920)
rem Frames go to advertising-short\frames\NNNN.jpg. Resumable: finished frames are skipped, so just run it again.
rem Runs every queue line in order, then re-reads queue.txt so new lines added while it runs get picked up.
cd /d "%~dp0"
if "%BLENDER%"=="" set BLENDER=C:\Program Files\Blender Foundation\Blender 5.3\blender.exe
set GPU=OPTIX
if "%RES%"=="" set RES=100
if "%SPP%"=="" set SPP=16
:again
set DID=0
for /f "usebackq tokens=1,2,3" %%a in ("queue.txt") do (
  echo === %%a %%b-%%c ===
  set FA=%%b& set FB=%%c
  call :one %%a %%b %%c
)
if exist queue_done.flag goto :eof
timeout /t 60 >nul
goto again
:one
set FA=%2
set FB=%3
"%BLENDER%" -b -P %1 >> render_log.txt 2>&1
goto :eof
