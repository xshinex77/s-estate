import subprocess, sys, os

def run_preview(app_id: str):
    path = f"preview/{app_id}/app.py"
    subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "app:app",
        "--reload",
        "--port", "0"
    ], cwd=os.path.dirname(path))
