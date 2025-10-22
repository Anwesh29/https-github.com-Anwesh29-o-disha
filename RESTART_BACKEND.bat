@echo off
echo ======================================
echo RESTARTING BACKEND SERVER
echo ======================================
echo.
echo This will restart your backend with the new authentication fixes.
echo.

cd backend

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting backend server...
echo Watch for these messages after login:
echo   [AUTH] Creating JWT token: user_id=xxx, user_type=XXX
echo   [AUTH] Login successful. Returning user_type=XXX
echo.
echo Press Ctrl+C to stop the server
echo.

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000

