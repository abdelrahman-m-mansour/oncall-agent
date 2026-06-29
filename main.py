from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from dotenv import load_dotenv
import os
import json
import httpx
from datetime import datetime

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")

app = FastAPI()

incident_log = []

class Alert(BaseModel):
    service: str
    alert: str
    severity: str
    details: str

async def send_slack_message(message: str):
    async with httpx.AsyncClient() as http:
        await http.post(SLACK_WEBHOOK_URL, json={"text": message})

@app.post("/alert")
async def handle_alert(alert: Alert):
    print(f"\n🚨 Alert received: {alert.alert} on {alert.service}")

    prompt = f"""
You are an expert on-call engineer AI agent.

An alert just fired in production. Analyze it and respond with a JSON object only, no extra text.

Alert details:
- Service: {alert.service}
- Alert: {alert.alert}
- Severity: {alert.severity}
- Details: {alert.details}

Respond with this exact JSON structure:
{{
  "root_cause": "your best guess at what caused this",
  "confidence": "high/medium/low",
  "immediate_action": "what should be done right now",
  "recommended_fix": "the proper long-term fix",
  "should_wake_human": true or false,
  "reason": "why you did or did not wake a human"
}}
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3
    )

    raw = response.choices[0].message.content.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    diagnosis = json.loads(raw)

    incident = {
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "service": alert.service,
        "alert": alert.alert,
        "severity": alert.severity,
        "diagnosis": diagnosis
    }
    incident_log.append(incident)

    print(f"✅ Diagnosis: {diagnosis['root_cause']}")
    print(f"👤 Wake human: {diagnosis['should_wake_human']}")

    if diagnosis["should_wake_human"]:
        await send_slack_message(
            f"🚨 *CRITICAL INCIDENT — Human needed*\n"
            f"*Service:* {alert.service}\n"
            f"*Alert:* {alert.alert}\n"
            f"*Root cause:* {diagnosis['root_cause']}\n"
            f"*Action needed:* {diagnosis['immediate_action']}"
        )
    else:
        await send_slack_message(
            f"✅ *Incident auto-resolved — No action needed*\n"
            f"*Service:* {alert.service}\n"
            f"*Alert:* {alert.alert}\n"
            f"*Root cause:* {diagnosis['root_cause']}\n"
            f"*Fix applied:* {diagnosis['immediate_action']}"
        )

    return incident

@app.get("/report")
async def morning_report():
    if not incident_log:
        return {"message": "No incidents overnight. All clear."}

    report_lines = [f"🌅 *Morning Incident Report — {datetime.now().strftime('%Y-%m-%d')}*\n"]
    report_lines.append(f"Total incidents: {len(incident_log)}\n")

    for i, inc in enumerate(incident_log, 1):
        emoji = "🚨" if inc["diagnosis"]["should_wake_human"] else "✅"
        report_lines.append(
            f"{emoji} *Incident {i}* — {inc['time']}\n"
            f"Service: {inc['service']} | Alert: {inc['alert']}\n"
            f"Root cause: {inc['diagnosis']['root_cause']}\n"
            f"Action taken: {inc['diagnosis']['immediate_action']}\n"
        )

    full_report = "\n".join(report_lines)
    await send_slack_message(full_report)

    return {
        "report_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_incidents": len(incident_log),
        "incidents": incident_log
    }

@app.get("/")
async def root():
    return {"status": "Agent is running and watching your systems"}