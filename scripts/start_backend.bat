@echo off
echo ========================================
echo FanZone Morocco - Backend Server Startup
echo ========================================
echo.

SET BACKEND_DIR=..\backend\ai_service
SET VENV_DIR=..\venv
SET REQUIREMENTS=%BACKEND_DIR%\requirements.txt

REM Check if Python is installed
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [91mERROR: Python is not installed or not in PATH[0m
    echo Please install Python 3.11+ from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Step 1: Setting up Python environment...
if not exist "%VENV_DIR%" (
    echo Creating virtual environment...
    python -m venv "%VENV_DIR%"
    if %ERRORLEVEL% neq 0 (
        echo [91mERROR: Failed to create virtual environment[0m
        pause
        exit /b 1
    )
)

REM Activate virtual environment
call "%VENV_DIR%\Scripts\activate.bat"
if %ERRORLEVEL% neq 0 (
    echo [91mERROR: Failed to activate virtual environment[0m
    pause
    exit /b 1
)

echo Step 2: Installing dependencies...
if exist "%REQUIREMENTS%" (
    pip install --upgrade pip
    pip install -r "%REQUIREMENTS%"
) else (
    echo [93mWarning: requirements.txt not found, installing default packages...[0m
    pip install fastapi uvicorn mysql-connector-python python-dotenv scikit-learn pandas numpy openai pydantic
)

echo Step 3: Creating environment file...
cd "%BACKEND_DIR%"
if not exist ".env" (
    echo Creating .env file...
    (
        echo DB_HOST=localhost
        echo DB_PORT=3306
        echo DB_NAME=fanzone_hotels
        echo DB_USER=root
        echo DB_PASSWORD=password
        echo OPENAI_API_KEY=your_openai_api_key_here
        echo APP_HOST=0.0.0.0
        echo APP_PORT=8000
        echo DEBUG=true
    ) > .env
    echo [93mNOTE: Please add your OpenAI API key to the .env file[0m
    echo [93m      You can get one from: https://platform.openai.com/api-keys[0m
    echo.
)

echo.
echo ========================================
echo [92mSTARTING BACKEND SERVER[0m
echo ========================================
echo.
echo API Server:    [94mhttp://localhost:8000[0m
echo API Docs:      [94mhttp://localhost:8000/docs[0m
echo Health Check:  [94mhttp://localhost:8000/health[0m
echo.
echo [93mPress Ctrl+C to stop the server[0m
echo.

REM Create logs directory if it doesn't exist
if not exist "..\..\logs" mkdir "..\..\logs"

REM Start the FastAPI server
uvicorn main:app --host 0.0.0.0 --port 8000 --reload --log-level info