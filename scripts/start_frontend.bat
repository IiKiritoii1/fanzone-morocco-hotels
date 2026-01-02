@echo off
echo ========================================
echo FanZone Morocco - Frontend Startup
echo ========================================
echo.

SET FRONTEND_DIR=..\frontend

REM Check if Node.js is installed
where node >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [91mERROR: Node.js is not installed or not in PATH[0m
    echo Please install Node.js 18+ from: https://nodejs.org/
    pause
    exit /b 1
)

where npm >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [91mERROR: npm is not installed[0m
    pause
    exit /b 1
)

echo Step 1: Checking frontend directory...
if not exist "%FRONTEND_DIR%" (
    echo [91mERROR: Frontend directory not found[0m
    echo Expected: %FRONTEND_DIR%
    pause
    exit /b 1
)

cd "%FRONTEND_DIR%"

echo Step 2: Installing dependencies...
if not exist "node_modules" (
    echo Installing node modules...
    npm install
) else (
    echo Node modules already installed, checking for updates...
    npm install
)

if %ERRORLEVEL% neq 0 (
    echo [93mWarning: Some dependencies may have issues, continuing...[0m
)

echo Step 3: Checking backend connection...
timeout /t 2 >nul
curl -s http://localhost:8000/health >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [93mWarning: Backend server not reachable at http://localhost:8000[0m
    echo [93mMake sure the backend server is running in another terminal[0m
    echo.
)

echo.
echo ========================================
echo [92mSTARTING FRONTEND SERVER[0m
echo ========================================
echo.
echo Frontend:      [94mhttp://localhost:3000[0m
echo Backend API:   [94mhttp://localhost:8000[0m
echo.
echo [93mPress Ctrl+C to stop the server[0m
echo.

REM Start the React development server
npm start