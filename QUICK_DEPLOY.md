# StudyHub AI Service - Quick Deploy to Render

## STEP 1: Push to GitHub (5 minutes)

Open Git Bash or Terminal in this folder and run:

```bash
cd "c:\xampp\htdocs\studyhub\ai_service"

# Initialize git
git init

# Add .gitignore
echo .env > .gitignore
echo __pycache__/ >> .gitignore
echo *.pyc >> .gitignore
echo .DS_Store >> .gitignore

# Add all files
git add .

# Commit
git commit -m "StudyHub AI Recommendation Service - Ready for Render deployment"

# Go to GitHub and create new repo:
# https://github.com/new
# Name: studyhub-ai
# Description: AI recommendation service for StudyHub platform
# Public or Private: Public (free) or Private
# Don't initialize with README

# Then run (replace YOUR_USERNAME with your GitHub username):
git remote add origin https://github.com/YOUR_USERNAME/studyhub-ai.git
git branch -M main
git push -u origin main
```

## STEP 2: Deploy on Render.com (10 minutes)

1. **Sign up:** Go to https://render.com
   - Click "Get Started for Free"
   - Sign up with GitHub (easiest)

2. **Create Web Service:**
   - Click "New +" button
   - Select "Web Service"
   - Click "Connect GitHub"
   - Find and select `studyhub-ai` repository
   - Click "Connect"

3. **Configure:**
   ```
   Name: studyhub-ai
   Region: Oregon (US West) - Free tier
   Branch: main
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2
   Instance Type: Free
   ```

4. **Add Environment Variables:**
   Click "Advanced" → Add these:
   ```
   FLASK_ENV = production
   DEBUG = false
   
   # Get these from InfinityFree or keep Aiven if you're using it
   DB_HOST = studyhub-db-stanleytazanu262-66a6.g.aivencloud.com
   DB_PORT = 12831
   DB_USER = avnadmin
   DB_PASS = [YOUR_AIVEN_PASSWORD]
   DB_NAME = defaultdb
   ```

5. **Deploy:**
   - Click "Create Web Service"
   - Wait 5-10 minutes
   - Service will be live at: https://studyhub-ai.onrender.com

6. **Test:**
   ```bash
   curl https://studyhub-ai.onrender.com/health
   ```
   Should return: `{"status":"ok"}`

## STEP 3: Update PHP (2 minutes)

Edit `c:\xampp\htdocs\studyhub\api\recommendations.php`:

Find line ~25 and change:
```php
define('AI_SERVICE_URL', 'http://localhost:5000');
```

To:
```php
define('AI_SERVICE_URL', 'https://studyhub-ai.onrender.com');
```

## DONE! ✅

Your AI service is now:
- Live on Render.com
- Auto-deploying on git push
- Connected to your database
- Ready to serve recommendations

## NEXT: Deploy main app to InfinityFree
