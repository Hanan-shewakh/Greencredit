@echo off
rem Run ONCE (repo owner only), after creating an EMPTY repository on GitHub.
cd /d "%~dp0"
if exist .git (echo This folder is already a Git repository. & pause & exit /b 1)
set /p REPO_URL=Paste the GitHub repository URL: 
if "%REPO_URL%"=="" (echo No URL entered. & pause & exit /b 1)
git init || goto :error
git checkout -b main || goto :error
git add . || goto :error
git commit -m "Add project skeleton" -m "Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_019MGDiB1i1By7AG4uurAS3Z" || goto :error
git branch ml || goto :error
git branch data || goto :error
git branch app || goto :error
git branch pitch || goto :error
git remote add origin "%REPO_URL%" || goto :error
git push -u origin main ml data app pitch || goto :error
echo Done: main, ml, data, app and pitch are on GitHub.
pause
exit /b 0
:error
echo Something failed. Read the message above.
pause
exit /b 1
