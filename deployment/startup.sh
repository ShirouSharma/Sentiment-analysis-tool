#!/bin/bash

# Sentiment Analysis Tool - Startup Script
# This script sets up and starts the Flask application

echo "=========================================="
echo "Sentiment Analysis Tool - Startup"
echo "=========================================="

# Configuration
PROJECT_DIR="/home/ubuntu/sentiment-analysis-tool"
VENV_DIR="$PROJECT_DIR/venv"
APP_FILE="app.py"

# Navigate to project directory
cd $PROJECT_DIR || exit 1

# Activate virtual environment
echo "Activating virtual environment..."
source $VENV_DIR/bin/activate || {
    echo "Error: Could not activate virtual environment"
    exit 1
}

# Check if model exists
if [ ! -f "data/trained_model.pkl" ]; then
    echo "Trained model not found. Training new model..."
    python3 -c "from model.sentiment_model import SentimentModel; model = SentimentModel(); model.train()" || {
        echo "Error: Model training failed"
        exit 1
    }
fi

# Start application with Gunicorn
echo "Starting Gunicorn server..."
gunicorn --workers 3 \
         --bind 0.0.0.0:5000 \
         --timeout 120 \
         --access-logfile logs/access.log \
         --error-logfile logs/error.log \
         app:app

echo "Application stopped."
