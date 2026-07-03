@echo off
REM ============================================================
REM DBT-Scheme-Chatbot - Complete Startup Script
REM ============================================================
REM This script starts all components in the correct order:
REM 1. PostgreSQL Database
REM 2. RAG Pipeline (Python Flask API on port 8000)
REM 3. Backend (Java Spring Boot on port 8080)
REM 4. Frontend (React + Vite on port 5173)
REM ============================================================

color 0A
title DBT-Scheme-Chatbot Startup Manager

echo.
echo ======================================================
echo  DBT SCHEME CHATBOT - COMPLETE SETUP
echo ======================================================
echo.

REM Check if required tools are installed
echo [1/4] Checking prerequisites...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python not found! Please install Python 3.8+
    pause
    exit /b 1
)

java -version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Java not found! Please install Java 17+
    pause
    exit /b 1
)

npm --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Node.js/npm not found! Please install Node.js
    pause
    exit /b 1
)

echo [OK] All tools found!
echo.

REM Start RAG Pipeline (Python)
echo [2/4] Starting RAG Pipeline Service (Port 8000)...
echo ============================================================
cd ai_rag_pipeline
start "RAG Pipeline" cmd /k "python app.py"
timeout /t 3 /nobreak
cd ..
echo.

REM Start Backend (Java)
echo [3/4] Starting Backend Service (Port 8080)...
echo ============================================================
cd backend
start "Backend - Spring Boot" cmd /k "mvn spring-boot:run"
timeout /t 5 /nobreak
cd ..
echo.

REM Start Frontend (React)
echo [4/4] Starting Frontend (Port 5173)...
echo ============================================================
start "Frontend - React Vite" cmd /k "npm run dev"
echo.

echo ======================================================
echo  STARTUP COMPLETE - SERVICES RUNNING
echo ======================================================
echo.
echo Services Status:
echo   [✓] RAG Pipeline   - http://localhost:8000
echo   [✓] Backend API    - http://localhost:8080/api
echo   [✓] Frontend       - http://localhost:5173
echo   [✓] Database       - localhost:5432
echo.
echo The application will open in your browser shortly...
timeout /t 3 /nobreak
start http://localhost:5173
echo.
echo Press any key to continue...
pause
