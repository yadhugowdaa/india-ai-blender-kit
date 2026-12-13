@echo off
cd /d "%~dp0.."
:wait
findstr /c:"ALLDONE" b23\render23.log >nul 2>&1
if errorlevel 1 (timeout /t 60 /nobreak >nul & goto wait)
git pull -q --no-edit
echo START 24 %time% > b24\render24.log
set GPU=1
set KEYS=../b24/keys24.json
set OUTD=../b24/fr
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python b16\scene16.py -- anim 16 1 1099 > b24\render24.txt 2>&1
echo DONE 24 %time% >> b24\render24.log
git add -f b24\fr b24\render24.log
git commit -q -m "b24 frames"
git pull -q --no-edit
git push -q
echo ALLDONE >> b24\render24.log
"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python assemble.py -- 24 "C:\Users\Yadhu Gowda\OneDrive\Desktop\Sokratesgonemad\Why india is behind in AI race 102\blocks\102-block24.mp4" > b24\assemble24.txt 2>&1
echo ASSEMBLED 24 %time% >> finish.log
