import os
import subprocess
import time

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Flags to hide the console window and detach from parent process
    CREATE_NO_WINDOW = 0x08000000
    DETACHED_PROCESS = 0x00000008
    CREATE_NEW_PROCESS_GROUP = 0x00000200
    SPAWN_FLAGS = CREATE_NO_WINDOW | DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    
    # 1. Start n8n Docker
    try:
        # First try to start the existing container
        docker_start = subprocess.run(
            ["docker", "start", "n8n-local"],
            capture_output=True,
            creationflags=CREATE_NO_WINDOW
        )
        if docker_start.returncode != 0:
            # If it fails, assume the container doesn't exist and run a new one
            subprocess.run(
                [
                    "docker", "run", "--name", "n8n-local", "-p", "5678:5678",
                    "-v", "n8n_data:/home/node/.n8n",
                    "-e", "N8N_HOST=localhost",
                    "-e", "N8N_PORT=5678",
                    "-e", "N8N_PROTOCOL=http",
                    "-e", "WEBHOOK_URL=http://localhost:5678",
                    "-d", "n8nio/n8n"
                ],
                creationflags=CREATE_NO_WINDOW
            )
    except Exception:
        # Docker might not be installed or not running, ignore for now
        pass

    # 2. Start Uvicorn processes using .venv
    venv_python = os.path.join(base_dir, ".venv", "Scripts", "python.exe")
    
    if os.path.exists(venv_python):
        # Open log files for stdout/stderr to prevent Uvicorn from crashing without a console
        api_log = open(os.path.join(base_dir, "api_log.txt"), "w")
        ui_log = open(os.path.join(base_dir, "ui_log.txt"), "w")

        # Start AI API Backend
        subprocess.Popen(
            [venv_python, "-m", "uvicorn", "api_emails_classifier:app", "--host", "0.0.0.0", "--port", "8000"],
            cwd=base_dir,
            stdout=api_log,
            stderr=subprocess.STDOUT,
            creationflags=SPAWN_FLAGS
        )
        
        # Start UI Backend
        subprocess.Popen(
            [venv_python, "-m", "uvicorn", "ui_backend:app", "--host", "0.0.0.0", "--port", "8001"],
            cwd=base_dir,
            stdout=ui_log,
            stderr=subprocess.STDOUT,
            creationflags=SPAWN_FLAGS
        )

    # 3. Wait 3 seconds to let servers start
    time.sleep(3)
    
    # 4. Open UI (index.html)
    index_path = os.path.join(base_dir, "index.html")
    if os.path.exists(index_path):
        os.startfile(index_path)

if __name__ == "__main__":
    main()
