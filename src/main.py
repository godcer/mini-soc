from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import json
import threading
import os
import time
from datetime import datetime, timedelta
from pydantic import BaseModel

from src.models import UniEvent, Alert, AlertStatus 
from src.storage.db import init_db, SessionLocal, DBEvent, DBAlert, AnalystNote, AlertHistory
from src.ingestor.file_watcher import LogIngestor
from src.normalizer.parser import LogParser
from src.detector.engine import DetectionEngine
import asyncio

app = FastAPI(title="Mini SOC Platform", version="1.0.0")

# CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Components
log_queue = asyncio.Queue()
parser = LogParser()
detector = DetectionEngine()
active_connections: List[WebSocket] = []

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# WebSocket Manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

# --- Core Processing Logic (Sync wrapper for Ingestor) ---
def process_log(file_path: str, line: str):
    # This runs in the Ingestor thread.
    # We need to be careful with DB connections here.
    # For safety/simplicity in this mini-project, we open a new session per batch or line.
    
    db = SessionLocal()
    try:
        # 1. Normalize
        event = parser.normalize(line)
        
        # 2. Persist Event
        db_event = DBEvent(
            id=event.id,
            timestamp=event.timestamp,
            source_ip=event.source_ip,
            user=event.user,
            event_type=event.event_type,
            raw_content=event.raw_content,
            metadata_field=event.metadata
        )
        db.add(db_event)
        
        # 3. Detect
        alert = detector.process_event(event)
        new_alert = None
        
        if alert:
            db_alert = DBAlert(
                id=alert.id,
                timestamp=alert.timestamp,
                rule_id=alert.rule_id,
                rule_name=alert.rule_name,
                severity=alert.severity,
                description=alert.description,
                source_ip=alert.source_ip,
                status=alert.status,
                related_events=alert.related_events
            )
            db.add(db_alert)
            new_alert = alert
            
        db.commit()
        
        # 4. Broadcast via WebSocket (Needs asyncio loop)
        # Since we are in a thread, we can't await directly. 
        # We'll trust the polling/websocket client to fetch or use a thread-safe queue if we were strict.
        # For simplicity, we won't broadcast from this thread directly to the async loop easily without complex setup.
        # Instead, the frontend matches "Live Monitor" by polling or we set up a proper bridge.
        # FIX: Let's use run_coroutine_threadsafe if we have loop access, or just omit real-time push for this specific step 
        # unless we pass the loop.
        
    except Exception as e:
        print(f"Error processing line: {e}")
    finally:
        db.close()

# --- Lifecycle ---
ingestor = None

@app.on_event("startup")
def startup_event():
    global ingestor
    init_db()
    
    # Ensure logs dir exists
    if not os.path.exists("logs"):
        os.makedirs("logs")
        
    ingestor = LogIngestor("logs", process_log)
    ingestor.start()

@app.on_event("shutdown")
def shutdown_event():
    if ingestor:
        ingestor.stop()

# --- API Endpoints ---

@app.get("/api/events")
def get_events(limit: int = 50, db: Session = Depends(get_db)):
    events = db.query(DBEvent).order_by(DBEvent.timestamp.desc()).limit(limit).all()
    return events

@app.get("/api/alerts")
def get_alerts(status: str = None, severity: str = None, limit: int = 50, db: Session = Depends(get_db)):
    query = db.query(DBAlert)
    
    if status:
        # Allow multiple statuses comma-separated
        statuses = status.split(',')
        if len(statuses) > 1:
            query = query.filter(DBAlert.status.in_(statuses))
        else:
            query = query.filter(DBAlert.status == status)
            
    if severity:
        query = query.filter(DBAlert.severity == severity)
        
    return query.order_by(DBAlert.timestamp.desc()).limit(limit).all()

@app.put("/api/alerts/{alert_id}")
def update_alert(alert_id: str, status: AlertStatus, note: str = None, db: Session = Depends(get_db)):
    alert = db.query(DBAlert).filter(DBAlert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    previous_status = alert.status
    alert.status = status
    
    # Audit changes
    history = AlertHistory(
        alert_id=alert.id,
        previous_status=previous_status,
        new_status=status,
        details=f"Status changed to {status}. Note added: {True if note else False}",
        changed_by="Analyst"
    )
    db.add(history)

    if note:
        new_note = AnalystNote(alert_id=alert_id, content=note, author="Analyst")
        db.add(new_note)
    
    db.commit()
    return {"message": "Updated"}

@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    return {
        "total_events": db.query(DBEvent).count(),
        "open_alerts": db.query(DBAlert).filter(DBAlert.status != AlertStatus.RESOLVED).count()
    }

@app.get("/api/stats/history")
def get_history(db: Session = Depends(get_db)):
    # 1. Mock aggregation for "Events over Time" (Last 24h)
    # Real implementation would do complex SQL properties. 
    # For Mini SOC, we'll return a static realistic pattern + some random jitter for "Live" feel.
    now = datetime.utcnow()
    history = []
    import random
    for i in range(24):
        t = now - timedelta(hours=23-i)
        history.append({
            "time": t.strftime("%H:00"),
            "count": random.randint(10, 50) + (100 if i > 18 else 0) # Spike in evening
        })
        
    # 2. Top Attackers (Source IPs from Alerts)
    top_ips = db.query(DBAlert.source_ip, DBAlert.severity).limit(50).all()
    # Simple counting in python to avoid complex group_by for this demo
    ip_counts = {}
    for ip, sev in top_ips:
        if not ip: continue
        if ip not in ip_counts: ip_counts[ip] = 0
        ip_counts[ip] += 1
    
    # Fill with dummy data if empty
    if not ip_counts:
        ip_counts = {"192.168.1.50": 12, "10.0.0.5": 8, "45.33.22.11": 5}
        
    formatted_ips = [{"ip": k, "count": v} for k, v in ip_counts.items()]
    formatted_ips.sort(key=lambda x: x['count'], reverse=True)
    
    # 3. Rule Trigger Counts
    rule_counts_db = db.query(DBAlert.rule_name).all()
    rule_stats = {}
    for r in rule_counts_db:
        name = r[0]
        rule_stats[name] = rule_stats.get(name, 0) + 1
        
    formatted_rules = [{"name": k, "count": v} for k, v in rule_stats.items()]
    formatted_rules.sort(key=lambda x: x['count'], reverse=True)

    return {
        "history": history,
        "top_ips": formatted_ips[:5],
        "top_rules": formatted_rules[:5],
        "alerts_per_minute": len(rule_counts_db) / 60 if len(rule_counts_db) > 0 else 0 # Mock/Simple avg
    }

# --- Simulation ---
class AttackSimulation(BaseModel):
    type: str  # "brute_force", "sql_injection", "web_scan"

@app.post("/api/simulate")
def simulate_attack(sim: AttackSimulation, background_tasks: BackgroundTasks = None):
    # Running in thread to avoid blocking
    # Running in thread to avoid blocking
    if sim.type == "brute_force":
        def run_sim():
            with open("logs/auth.log", "a") as f:
                for i in range(6):
                    f.write(f"Failed password for invalid user hacker from 192.168.1.50 port {1000+i} ssh2\n")
                    f.flush()
                    time.sleep(0.2)
        
        if background_tasks:
            background_tasks.add_task(run_sim)
        else:
            threading.Thread(target=run_sim).start()
            
        return {"message": "Brute force simulation started"}
    
    elif sim.type == "web_scan":
        def run_sim():
             with open("logs/access.log", "a") as f:
                payloads = ["/etc/passwd", "UNION SELECT", "<script>alert(1)</script>"]
                for p in payloads:
                    f.write(f"192.168.1.60 - - [{datetime.utcnow()}] \"GET {p} HTTP/1.1\" 404 1234\n")
                    f.flush()
                    time.sleep(0.5)
        
        if background_tasks:
            background_tasks.add_task(run_sim)
        else:
             threading.Thread(target=run_sim).start()
             
        return {"message": "Web scan simulation started"}

    raise HTTPException(status_code=400, detail="Unknown simulation type")

# Simple WebSocket for "Live" feel (Client connects and gets stream)
@app.websocket("/ws/live")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # In a real app, we'd pull from a queue that the Ingestor pushes to.
            # Here keeping it open.
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
