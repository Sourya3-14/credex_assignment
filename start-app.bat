@echo off
setlocal
cd /d "%~dp0"

if not exist "backend\.venv\Scripts\uvicorn.exe" (
  echo [ERROR] backend\.venv not found. Run:
  echo   cd backend ^&^& python -m venv .venv ^&^& .\.venv\Scripts\pip install -r requirements.txt
  pause
  exit /b 1
)

if not exist "frontend\node_modules" (
  echo [ERROR] frontend\node_modules not found. Run:
  echo   cd frontend ^&^& npm install
  pause
  exit /b 1
)

echo Starting TokenTrim Backend on http://localhost:8000 ...
start "TokenTrim Backend (FastAPI)" cmd /k "cd /d "%~dp0backend" && .venv\Scripts\uvicorn app.main:app --reload --port 8000"

echo Starting TokenTrim Frontend on http://localhost:5173 ...
start "TokenTrim Frontend (Vite)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo Both servers are launching in separate windows:
echo   Frontend: http://localhost:5173
echo   Backend:  http://localhost:8000/docs
endlocal
