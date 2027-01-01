from fastapi import FastAPI, WebSocket, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
import asyncio
import json
from datetime import datetime

# Local Modules
from backend.auth import auth_manager, authenticate_user
from backend.alerts import alert_system
from backend.carbon import demo_stats, live_unavailable
from fastapi.responses import JSONResponse

app = FastAPI(title="Campus Carbon API - Advanced")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

connected_clients = []

@app.get("/")
async def root():
    return {"status": "online", "message": "Campus Carbon API prototype", "data_mode": "synthetic_demo", "measured_data": "unavailable"}

# AUTH ENDPOINTS
@app.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = auth_manager.create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/users/me")
async def read_users_me(current_user: dict = Depends(auth_manager.verify_token)):
    return current_user

# ALERT ENDPOINTS
@app.get("/alerts")
async def get_alerts():
    return alert_system.get_active_alerts()

@app.post("/alerts/clear/{alert_id}")
async def clear_alert(alert_id: str):
    alert_system.clear_alert(alert_id)
    return {"status": "cleared"}

# WEBSOCKET
@app.websocket("/ws/campus")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            # Monitor connection
            await websocket.receive_text()
    except Exception:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

async def broadcast_metric(data: dict):
    # Check for alerts before broadcasting
    if "power_kw" in data:
        await alert_system.check_power_alert(data.get("device_id", "unknown"), data["power_kw"])
    
    for client in connected_clients.copy():
        try:
            await client.send_json(data)
        except Exception:
            connected_clients.remove(client)

# Demonstration data is separate from measured campus accounting.
@app.get("/stats/demo")
async def synthetic_stats():
    return demo_stats()


@app.get("/stats/live")
async def live_stats():
    # Existing rows have unknown energy semantics/provenance and 0.85 is not
    # a documented applicable factor. Do not query/mix them or invent totals.
    return JSONResponse(status_code=503, content=live_unavailable())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
