@echo off
REM Script to start the FastAPI development server
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting FastAPI development server...
echo Server will be available at http://localhost:8000
echo API docs available at http://localhost:8000/docs
echo.
uvicorn main:app --reload --host 0.0.0.0 --port 8000

