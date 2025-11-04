@echo off
echo ========================================
echo FINAL PUSH TO GITHUB
echo ========================================
echo.

cd /d D:\zakaiot

echo Adding README...
git add README_ULTIMATE.md

echo Committing...
git commit -m "Add comprehensive README for ultimate fire detection system"

echo Pushing to GitHub...
git push origin main

echo.
echo ========================================
echo DONE! Check: https://github.com/Nexuszzz/geminianiot
echo ========================================
pause
