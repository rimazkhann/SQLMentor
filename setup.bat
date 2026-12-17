@echo off
setlocal
cd /d "%~dp0"
python --version >nul 2>&1
if errorlevel 1 goto python_missing
python -c "import sys; assert sys.version_info >= (3,11)" >nul 2>&1
if errorlevel 1 goto python_missing
java -version >nul 2>&1
if errorlevel 1 echo WARNING: Java was not found. Labelled graph traversal fallback will be used.
if not exist .venv\Scripts\python.exe python -m venv .venv
if not exist .venv\Scripts\python.exe goto failed
.venv\Scripts\python.exe -m pip --version >nul 2>&1
if errorlevel 1 python -m pip --python .venv\Scripts\python.exe install pip
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe scripts\init_application.py
if errorlevel 1 goto failed
.venv\Scripts\python.exe scripts\validate_ontology.py
if errorlevel 1 goto failed
.venv\Scripts\python.exe scripts\validate_exercises.py
if errorlevel 1 goto failed
echo Setup complete. Run run.bat and open http://localhost:5000
echo Optional demo accounts: .venv\Scripts\python.exe scripts\seed_demo_data.py
exit /b 0
:python_missing
echo Python 3.11 or newer is required. Install it from python.org, then run setup again.
exit /b 1
:failed
echo Setup failed. Review the error above. No system software has been installed.
exit /b 1
