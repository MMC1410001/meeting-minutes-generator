from datetime import datetime
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import urllib.parse
from pymongo import MongoClient
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost",
        "https://api.example.com",
        "https://api.example.com",
        "*",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

user = urllib.parse.quote_plus("admin")
pw = urllib.parse.quote_plus("AcmeaiPharma@123")
mongo_uri = f"mongodb://{user}:{pw}@203.0.113.10:27017/?authSource=admin"
mongo_client = MongoClient(mongo_uri)

# Acmevoice DB
acmevoice_db = mongo_client["acmevoice_db"]
acmevoice_minutes = acmevoice_db["acmevoice_agent_sessions"]
agents = acmevoice_db["agents"]
onef_sessions = acmevoice_db["1f_dev_session"]
twilio_sessions = acmevoice_db["twilio_ivr_session"]

# RPG DB
rpg_db = mongo_client["rpg_calls"]
rpg_minutes = rpg_db["acmevoice-web-rpg"]

# Acmehealth DB
acmehealth_db = mongo_client["acmehealthDB"]
acmehealth_record = acmehealth_db["acmehealth_records"]
acmehealth_dev_record = acmehealth_db["acmehealth_rb_records"]

# Acmeqa DB
acmeqa_db = mongo_client["acmeqaDB"]
acmeqa_record = acmeqa_db["acmeqa_records"]
acmeqa_dev_record = acmeqa_db["acmeqa_dev_records"]

class SessionInfo(BaseModel):
    project: str
    name: str
    env: str
    started_at: str
    ended_at: str
    duration_minutes: float

def format_datetime(dt_str: str) -> str:
    if not dt_str:
        return ""
    try:
        dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return dt_str

@app.get("/sessions/summary", response_model=list[SessionInfo])
async def get_sessions_summary():
    result = []

    # Acmevoice Agent Sessions
    try:
        agent_map = {}
        for ag in agents.find({}):
            aid = str(ag.get("agentId"))
            if aid:
                agent_map[aid] = ag.get("name", "")

        for doc in acmevoice_minutes.find({}):
            name = agent_map.get(doc.get("agent_id"), f"Unknown Agent ({doc.get('agent_id')})")
            started_at = format_datetime(doc.get("started_at"))
            ended_at = format_datetime(doc.get("ended_at"))
            duration_minutes = round(doc.get("duration_seconds", 0) / 60, 2)

            result.append(SessionInfo(
                project="Acmevoice",
                name=name,
                env="prod",
                started_at=started_at,
                ended_at=ended_at,
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error Acmevoice Sessions: {e}")

    # acmefinance Dev
    try:
        for doc in onef_sessions.find({}):
            started_at = format_datetime(doc.get("started_at"))
            ended_at = format_datetime(doc.get("ended_at"))
            duration_obj = doc.get("duration", {})
            duration_minutes = round(duration_obj.get("seconds", 0) / 60, 2)

            result.append(SessionInfo(
                project="Acmevoice",
                name="acmefinance",
                env="dev",
                started_at=started_at,
                ended_at=ended_at,
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error acmefinance Sessions: {e}")

    # Twilio IVR
    try:
        for doc in twilio_sessions.find({}):
            started_at = format_datetime(doc.get("started_at"))
            ended_at = format_datetime(doc.get("ended_at"))
            duration_obj = doc.get("duration", {})
            duration_minutes = round(duration_obj.get("seconds", 0) / 60, 2)

            result.append(SessionInfo(
                project="Acmevoice",
                name="Twilio IVR",
                env="prod",
                started_at=started_at,
                ended_at=ended_at,
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error Twilio Sessions: {e}")

    # RPG Acmevoice
    try:
        for doc in rpg_minutes.find({}):
            started_at = format_datetime(doc.get("started_at"))
            ended_at = format_datetime(doc.get("ended_at"))
            duration_sec = doc.get("duration_seconds") or doc.get("duration", {}).get("seconds", 0)
            duration_minutes = round(duration_sec / 60, 2)

            result.append(SessionInfo(
                project="Acmevoice",
                name="RPG Pharma",
                env="prod",
                started_at=started_at,
                ended_at=ended_at,
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error RPG Sessions: {e}")

    # Acmehealth Prod & Dev
    try:
        for doc in acmehealth_record.find({}):
            started_at = format_datetime(doc.get("created_at"))
            duration_minutes = float(doc.get("duration_minutes", 0))
            result.append(SessionInfo(
                project="Acmeai",
                name="Acmehealth Pharma",
                env="prod",
                started_at=started_at,
                ended_at="",
                duration_minutes=duration_minutes
            ))
        for doc in acmehealth_dev_record.find({}):
            started_at = format_datetime(doc.get("created_at"))
            duration_minutes = float(doc.get("duration_minutes", 0))
            result.append(SessionInfo(
                project="Acmeai",
                name="Acmehealth Pharma",
                env="dev",
                started_at=started_at,
                ended_at="",
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error Acmehealth Records: {e}")

    # Acmeqa Prod & Dev
    try:
        for doc in acmeqa_record.find({}):
            started_at = format_datetime(doc.get("created_at"))
            duration_minutes = float(doc.get("duration_minutes", 0))
            result.append(SessionInfo(
                project="Acmeai",
                name="Acmeqa Pharma",
                env="prod",
                started_at=started_at,
                ended_at="",
                duration_minutes=duration_minutes
            ))
        for doc in acmeqa_dev_record.find({}):
            started_at = format_datetime(doc.get("created_at"))
            duration_minutes = float(doc.get("duration_minutes", 0))
            result.append(SessionInfo(
                project="Acmeai",
                name="Acmeqa Pharma",
                env="dev",
                started_at=started_at,
                ended_at="",
                duration_minutes=duration_minutes
            ))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error Acmeqa Records: {e}")

    return result
