@echo off
setlocal
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Run setup.bat first.
 exit /b 1
)
if exist .env for /f "usebackq eol=# tokens=1,* delims==" %%A in (".env") do set "%%A=%%B"
echo SQLMentor: http://localhost:5000
.venv\Scripts\python.exe app.py
