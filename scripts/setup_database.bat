@echo off
SETLOCAL EnableExtensions EnableDelayedExpansion

echo ========================================
echo FanZone Morocco - Database Setup (Windows)
echo ========================================
echo.

REM Colors
SET GREEN=[92m
SET RED=[91m
SET YELLOW=[93m
SET NC=[0m

REM Configuration
SET DB_HOST=localhost
SET DB_PORT=3306
SET DB_USER=root
SET DB_PASSWORD=root123
SET DB_NAME=fanzone_hotels

REM MySQL binary path - CHANGE THIS IF YOUR INSTALL LOCATION IS DIFFERENT
SET MYSQL_BIN="C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe"

echo Checking MySQL installation...
if not exist %MYSQL_BIN% (
    echo %RED%ERROR: MySQL not found at %MYSQL_BIN%%NC%
    echo Please install MySQL from: https://dev.mysql.com/downloads/installer/
    echo.
    pause
    exit /b 1
)
echo %GREEN%✓ MySQL executable found%NC%

echo Checking MySQL service...
net start | findstr /i "mysql" >nul
if errorlevel 1 (
    echo %YELLOW%Starting MySQL service...%NC%
    net start mysql80 >nul 2>nul || net start mysql >nul 2>nul
    timeout /t 3 >nul
)

echo.
echo %YELLOW%Step 1: Creating database '%DB_NAME%'...%NC%
%MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% -e "CREATE DATABASE IF NOT EXISTS %DB_NAME% CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
if errorlevel 1 (
    echo %RED%ERROR: Could not connect to MySQL%NC%
    echo Please check:
    echo 1. MySQL service is running
    echo 2. Username: %DB_USER%
    echo 3. Password: %DB_PASSWORD%
    pause
    exit /b 1
)
echo %GREEN%✓ Database created%NC%

echo.
echo %YELLOW%Step 2: Creating tables...%NC%
if exist "..\database\init.sql" (
    %MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% %DB_NAME% < "..\database\init.sql"
    echo %GREEN%✓ Base tables created%NC%
) else (
    echo %YELLOW%Warning: init.sql not found, using migrations...%NC%
)

echo.
echo %YELLOW%Step 3: Running migrations...%NC%
if exist "..\database\migrations\001_create_base_tables.sql" (
    %MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% %DB_NAME% < "..\database\migrations\001_create_base_tables.sql"
    echo %GREEN%✓ Migration 001 applied%NC%
)

if exist "..\database\migrations\002_insert_stadiums_data.sql" (
    %MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% %DB_NAME% < "..\database\migrations\002_insert_stadiums_data.sql"
    echo %GREEN%✓ Migration 002 applied%NC%
)

echo.
echo %YELLOW%Step 4: Inserting sample data...%NC%
if exist "..\database\sample_data.sql" (
    %MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% %DB_NAME% < "..\database\sample_data.sql"
    echo %GREEN%✓ Sample data inserted%NC%
)

echo.
echo %YELLOW%Step 5: Verifying setup...%NC%
%MYSQL_BIN% -u %DB_USER% -p%DB_PASSWORD% -h %DB_HOST% -P %DB_PORT% %DB_NAME% --skip-column-names -e "SELECT 'Hotels:', COUNT(*) FROM hotels UNION SELECT 'Facilities:', COUNT(*) FROM facilities UNION SELECT 'Stadiums:', COUNT(*) FROM stadiums;"

if not errorlevel 1 (
    echo.
    echo ========================================
    echo %GREEN%DATABASE SETUP COMPLETED SUCCESSFULLY!%NC%
    echo ========================================
    echo.
    echo Database: %DB_NAME%
    echo Host: %DB_HOST%:%DB_PORT%
    echo User: %DB_USER%
    echo.
    echo You can now start the backend and frontend servers.
) else (
    echo %RED%ERROR: Database verification failed%NC%
)

echo.
pause
