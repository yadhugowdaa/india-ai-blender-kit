@echo off
cd /d "%~dp0.."
:wait
findstr /c:"ALLDONE" b24\render24.log >nul 2>&1
if errorlevel 1 (timeout /t 60 /nobreak >nul & goto wait)
git pull -q --no-edit
echo START 25 %time% > b25\render25.log
set GPU=1
set KEYS=../b25/keys25.json
set OUTD=../b25/fr
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python b16\scene16.py -- anim 16 1 883 > b25\render25.txt 2>&1
echo DONE 25 %time% >> b25\render25.log
git add -f b25\fr b25\render25.log
git commit -q -m "b25 frames"
git pull -q --no-edit
git push -q
echo ALLDONE >> b25\render25.log
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python assemble.py -- 25 "C:\Users\Yadhu Gowda\OneDrive\Desktop\Sokratesgonemad\Why india is behind in AI race 102\blocks\102-block25.mp4" > b25\assemble25.txt 2>&1
echo ASSEMBLED 25 %time% >> finish.log
