@echo off
cd /d "%~dp0"
where gradle >nul 2>nul
if errorlevel 1 (
 echo Chybi Gradle 8.9. Pouzij Android Studio nebo GitHub Actions podle README.
 pause
 exit /b 1
)
call gradle :watch:assembleDebug :phone:assembleDebug
if errorlevel 1 (
 echo Sestaveni selhalo. Nepokracuj v instalaci.
 pause
 exit /b 1
)
copy /y "watch\build\outputs\apk\debug\watch-debug.apk" .
copy /y "phone\build\outputs\apk\debug\phone-debug.apk" .
echo APK sestaveny. TEST-INSTALACE.cmd je pouze zkusebni instalace, nikoli flash ROM.
pause
