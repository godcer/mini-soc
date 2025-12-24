import subprocess
import time
import sys
import os
import signal

def start_services():
    print("🚀 Starting Mini SOC Platform...")

    # 1. Start Backend
    print("🔵 Starting Backend (FastAPI)...")
    
    # Determine python executable (prefer venv)
    python_cmd = sys.executable
    venv_python = os.path.join(os.getcwd(), "venv", "Scripts", "python.exe")
    if os.path.exists(venv_python):
        print(f"   Using venv: {venv_python}")
        python_cmd = venv_python
    else:
        print(f"   Using system python: {python_cmd}")

    backend = subprocess.Popen(
        [python_cmd, "-m", "uvicorn", "src.main:app", "--reload", "--host", "127.0.0.1", "--port", "8000"],
        cwd=os.getcwd()
    )

    # 2. Start Frontend
    print("🟢 Starting Frontend (Vite)...")
    frontend_cwd = os.path.join(os.getcwd(), "frontend")
    # Use npm via shell to resolve path easily on Windows
    frontend = subprocess.Popen(
        ["npm", "run", "dev"],
        cwd=frontend_cwd,
        shell=True
    )

    print("\n✅ Services are running!")
    print("   👉 Dashboard: http://localhost:5173")
    print("   👉 Backend API: http://127.0.0.1:8000/docs")
    print("\nPress Ctrl+C to stop all services.")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Stopping services...")
        backend.terminate()
        # Frontend via shell=True on Windows is tricky to kill tree, but locally 'npm run dev' usually dies with parent or we leave it.
        # For better cleanup on Windows without extra deps:
        if os.name == 'nt':
            subprocess.call(['taskkill', '/F', '/T', '/PID', str(frontend.pid)])
        else:
            frontend.terminate()
        
        print("Done.")

if __name__ == "__main__":
    start_services()
