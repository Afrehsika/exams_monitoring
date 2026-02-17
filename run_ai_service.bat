@echo off
echo Starting AI Microservice...
cd ai_service
..\venv\Scripts\python -m uvicorn main:app --reload --port 8001
pause
