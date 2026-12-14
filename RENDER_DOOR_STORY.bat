@echo off
echo Installing (first time only, a few minutes)...
call npm install
echo Rendering the video...
call npx remotion render src/index.ts Final out\door-story.mp4 --props=projects/whistle/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
echo.
echo Done. Your video is out\door-story.mp4
pause
