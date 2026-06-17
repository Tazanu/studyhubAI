@echo off
echo ========================================
echo  Preparing AI Service for GitHub
echo ========================================
echo.

cd /d "%~dp0"

echo [1/5] Creating .gitignore...
echo .env > .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo .DS_Store >> .gitignore
echo *.log >> .gitignore

echo [2/5] Initializing git repository...
git init

echo [3/5] Adding all files...
git add .

echo [4/5] Creating commit...
git commit -m "StudyHub AI Recommendation Service - Ready for Render deployment"

echo.
echo ========================================
echo  Git repository initialized!
echo ========================================
echo.
echo NEXT STEPS:
echo.
echo 1. Go to: https://github.com/new
echo 2. Create new repository named: studyhub-ai
echo 3. Keep it PUBLIC (free)
echo 4. Do NOT initialize with README
echo 5. Copy the repository URL
echo.
echo 6. Then run these commands (replace YOUR_USERNAME):
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/studyhub-ai.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo Press any key to open GitHub...
pause >nul
start https://github.com/new
