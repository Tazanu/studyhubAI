#!/bin/bash
# Render.com Build Script for StudyHub AI Service

echo "🚀 Building StudyHub AI Recommendation Service..."

# Install Python dependencies
pip install --upgrade pip
pip install -r requirements.txt

echo "✅ Build complete!"
echo "📊 Installed packages:"
pip list

echo "🎯 Ready to start with: gunicorn app:app"
