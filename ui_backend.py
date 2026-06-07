from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import requests
import subprocess
import os

app = FastAPI(title="Email Classifier UI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

N8N_WEBHOOK_URL = "http://localhost:5678/webhook/classify-email"

@app.post("/start")
def start():
    try:
        r = requests.post(N8N_WEBHOOK_URL, json={}, timeout=60)
        if not r.ok:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        return r.json()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=str(e))

@app.post("/stop")
def stop():
    try:
        bat_path = os.path.join(os.path.dirname(__file__), "stop_all.bat")
        subprocess.Popen([bat_path], cwd=os.path.dirname(__file__), creationflags=subprocess.CREATE_NEW_CONSOLE)
        return {"message": "Stopping all processes..."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/test")
def test():
    return {"status": "ok"}