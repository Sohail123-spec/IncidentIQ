import os, sqlite3, json, uuid, logging
from datetime import datetime, timezone
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from typing import Literal
from dotenv import load_dotenv
from memory import OfflineMemory, HindsightMemory
from examples import SCENARIOS, RECURRENCE

load_dotenv()
ROOT = Path(__file__).parent
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("incidentiq")
MODE = os.getenv("INCIDENTIQ_MODE", "offline").lower()
if MODE not in ("offline","hindsight"):
    raise RuntimeError("INCIDENTIQ_MODE must be offline or hindsight")
DB = Path(os.getenv("INCIDENTIQ_DB", str(ROOT/"data/incidents.db")))
BANK = os.getenv("HINDSIGHT_BANK_ID", "incidentiq-demo")

def connect():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c=sqlite3.connect(DB, timeout=20)
    c.row_factory=sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS incidents (id TEXT PRIMARY KEY, body TEXT NOT NULL, sync TEXT NOT NULL, created TEXT NOT NULL)")
    c.commit()
    return c

def history():
    with connect() as c:
        return [{**json.loads(r["body"]),"id":r["id"],"sync":r["sync"],"created":r["created"]}
                for r in c.execute("SELECT * FROM incidents ORDER BY created DESC")]

def adapter():
    if MODE == "offline":
        return OfflineMemory()
    return HindsightMemory(os.getenv("HINDSIGHT_BASE_URL","http://localhost:8888"),
                           os.getenv("HINDSIGHT_API_KEY",""), BANK)

class Incident(BaseModel):
    service: str = Field(min_length=1,max_length=100)
    severity: Literal["P1","P2","P3","P4"]
    title: str = Field(min_length=1,max_length=180)
    symptoms: str = Field(min_length=1,max_length=4000)
    logs: str = Field(default="",max_length=4000)

class Resolution(Incident):
    cause: str = Field(min_length=1,max_length=2000)
    resolution: str = Field(min_length=1,max_length=3000)
    verification: str = Field(min_length=1,max_length=2000)
    lesson: str = Field(min_length=1,max_length=2000)
    confirmed: Literal[True]

class Investigation(Incident):
    use_memory: bool = True

app=FastAPI(title="IncidentIQ",version="1.0.0")
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")

@app.get("/")
def index():
    return FileResponse(ROOT/"static/index.html")

@app.get("/api/status")
def status():
    rows=history()
    return {"mode":MODE,"bank":BANK if MODE=="hindsight" else "local SQLite",
            "total":len(rows),"synced":sum(r["sync"]==MODE for r in rows),
            "pending":sum(r["sync"]=="pending" for r in rows),
            "services":len(set(r["service"] for r in rows))}

@app.get("/api/examples")
def examples():
    return {"historical":SCENARIOS,"recurrence":RECURRENCE}

@app.get("/api/history")
def get_history():
    return history()

def sync_record(record):
    try:
        adapter().retain(record)
    except Exception:
        log.exception("Retain failed for %s",record["id"])
        return False
    with connect() as c:
        c.execute("UPDATE incidents SET sync=? WHERE id=?", (MODE,record["id"]))
    return True

@app.post("/api/resolve")
def resolve(body: Resolution):
    data=body.model_dump(exclude={"confirmed"})
    if any(not v.strip() for k,v in data.items() if k != "logs" and isinstance(v,str)):
        raise HTTPException(422,"Required fields cannot be blank.")
    key="INC-"+uuid.uuid4().hex[:10].upper()
    created=datetime.now(timezone.utc).isoformat()
    with connect() as c:
        c.execute("INSERT INTO incidents VALUES (?,?,?,?)",(key,json.dumps(data),"pending",created))
    ok=sync_record({"id":key,**data})
    return {"id":key,"sync":MODE if ok else "pending",
            "message":"Verified incident saved and retained." if ok else "Saved locally; memory retention failed. Retry from history."}

@app.post("/api/history/{incident_id}/retry")
def retry(incident_id: str):
    record=next((r for r in history() if r["id"]==incident_id),None)
    if not record: raise HTTPException(404,"Unknown incident")
    if record["sync"]==MODE: return {"id":incident_id,"sync":MODE,"message":"Already retained."}
    ok=sync_record(record)
    return {"id":incident_id,"sync":MODE if ok else record["sync"],"message":"Retention successful." if ok else "Retention failed. Check configuration."}

def baseline(incident):
    return ("Current root cause is unknown. Start with read-only checks:\n"
            "1. Confirm scope, error rate, latency and affected users for "+incident.service+".\n"
            "2. Correlate onset with deployment/configuration changes and dependency health.\n"
            "3. Inspect logs, saturation metrics and traces; compare with a known-good interval.\n"
            "4. Escalate according to severity "+incident.severity+"; obtain approval before changes.\n"
            "5. Verify recovery using service-level metrics and representative requests.")

@app.post("/api/investigate")
def investigate(incident: Investigation):
    base=baseline(incident)
    if not incident.use_memory:
        return {"recommendation":base,"evidence":[],"trace":["Observe","Memory disabled","Baseline triage"],"mode":"baseline"}
    query=" | ".join([incident.service,incident.title,incident.symptoms,incident.logs])
    try:
        mem=adapter()
        matches=mem.recall(query,[r for r in history() if r["sync"]==MODE],incident.service)
        reflection=mem.reflect(query,matches)
    except Exception:
        log.exception("Memory investigation failed")
        raise HTTPException(503,"Memory service failed. Check configuration. You can still run baseline triage.")
    return {"recommendation":reflection or base,"evidence":matches,
            "trace":["Observe", "Recall ("+str(len(matches))+" memories)",
                     "Reflect" if matches else "No match · baseline"],"mode":MODE}

if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=8000)
