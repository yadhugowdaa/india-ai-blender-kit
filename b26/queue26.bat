@echo off
cd /d "%~dp0.."
:wait
findstr /c:"ALLDONE" b25\render25.log >nul 2>&1
if errorlevel 1 (timeout /t 60 /nobreak >nul & goto wait)
git pull -q --no-edit
echo START 26 %time% > b26\render26.log
set GPU=1
set KEYS=../b26/keys26.json
set OUTD=../b26/fr
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python b16\scene16.py -- anim 16 1 808 > b26\render26.txt 2>&1
echo DONE 26 %time% >> b26\render26.log
git add -f b26\fr b26\render26.log
git commit -q -m "b26 frames"
git pull -q --no-edit
git push -q
echo ALLDONE >> b26\render26.log
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python assemble.py -- 26 "C:\Users\Yadhu Gowda\OneDrive\Desktop\Sokratesgonemad\Why india is behind in AI race 102\blocks\102-block26.mp4" > b26\assemble26.txt 2>&1
echo ASSEMBLED 26 %time% >> finish.log
