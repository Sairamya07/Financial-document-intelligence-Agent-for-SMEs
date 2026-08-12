import os
import sys
import subprocess
import time
import signal

def run_processes():
    print("==================================================================")
    print("       STARTING FINANCIAL DOCUMENT INTELLIGENCE AGENT Foundation   ")
    print("==================================================================")

    # Detect directories
    root_dir = os.path.dirname(os.path.abspath(__file__))
    web_dir = os.path.join(root_dir, "web")
    uploads_dir = os.path.join(root_dir, "uploads")
    
    # Ensure uploads folder exists
    os.makedirs(uploads_dir, exist_ok=True)
    
    # 1. Start FastAPI Backend (Uvicorn)
    # We will launch uvicorn via python -m uvicorn app.main:app
    print("[SYSTEM] Launching FastAPI Backend on http://localhost:8000...")
    backend_env = os.environ.copy()
    backend_env["PYTHONPATH"] = root_dir
    
    backend_cmd = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000", "--reload"]
    backend_proc = subprocess.Popen(
        backend_cmd,
        cwd=root_dir,
        env=backend_env
    )
    
    # 2. Start Vite Frontend (npm run dev)
    print("[SYSTEM] Launching Vite Frontend on http://localhost:5173...")
    
    # On Windows, npm is a cmd script, so shell=True is highly recommended
    use_shell = sys.platform == "win32"
    frontend_cmd = ["npm", "run", "dev"]
    
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        cwd=web_dir,
        shell=use_shell
    )
    
    print("[SYSTEM] Both services are starting. Press Ctrl+C to terminate.")
    
    try:
        # Keep the python parent process alive and monitor child processes
        while True:
            time.sleep(1)
            # Check if any process terminated early
            if backend_proc.poll() is not None:
                print("[ERROR] FastAPI backend team process terminated unexpectedly.")
                break
            if frontend_proc.poll() is not None:
                print("[ERROR] Vite Frontend process terminated unexpectedly.")
                break
    except KeyboardInterrupt:
        print("\n[SYSTEM] Terminating services...")
    finally:
        # Gracefully shut down both child processes
        try:
            print("[SYSTEM] Stopping Frontend...")
            if sys.platform == "win32":
                # Windows taskkill helps handle shell=True command subprocess trees
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(frontend_proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                frontend_proc.terminate()
        except Exception:
            pass

        try:
            print("[SYSTEM] Stopping Backend...")
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/T", "/PID", str(backend_proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                backend_proc.terminate()
        except Exception:
            pass
            
        print("[SYSTEM] All servers shut down cleanly.")

if __name__ == "__main__":
    run_processes()
