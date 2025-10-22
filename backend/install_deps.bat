@echo off
REM Script to install backend dependencies on Windows
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing requirements...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Installation complete!
echo.
echo To start the server, run:
echo uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause

