import os
import subprocess
import sys
import time
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def run_backend():
    print("--- Starting FastAPI Backend ---")
    python_exe = os.path.join(BASE_DIR, ".venv", "Scripts", "python.exe")
    if not os.path.exists(python_exe):
        python_exe = "py" # Fallback
        
    cmd = [python_exe, "-m", "uvicorn", "backend.app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
    try:
        subprocess.run(cmd, cwd=BASE_DIR, check=True)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Backend crashed: {e}")

def run_frontend():
    print("--- Starting Vite Frontend ---")
    frontend_dir = os.path.join(BASE_DIR, "frontend")
    
    # Check if node_modules exists
    if not os.path.exists(os.path.join(frontend_dir, "node_modules")):
        print("node_modules not found in frontend. Running npm install...")
        subprocess.run("npm install", shell=True, cwd=frontend_dir, check=True)
        
    cmd = "npm run dev"
    try:
        subprocess.run(cmd, shell=True, cwd=frontend_dir, check=True)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Frontend crashed: {e}")

if __name__ == "__main__":
    # Ensure database is set up
    db_path = os.path.join(BASE_DIR, "backend", "data", "finance.db")
    if not os.path.exists(db_path):
        print("Database not found. Bootstrapping data and generating policies first...")
        python_exe = os.path.join(BASE_DIR, ".venv", "Scripts", "python.exe")
        if not os.path.exists(python_exe):
            python_exe = "py"
        subprocess.run([python_exe, "backend/setup_all.py"], cwd=BASE_DIR, check=True)

    backend_thread = threading.Thread(target=run_backend, daemon=True)
    backend_thread.start()
    
    # Give backend a moment to boot
    time.sleep(2)
    
    # Run frontend in main thread (so ctrl+c stops both)
    run_frontend()
