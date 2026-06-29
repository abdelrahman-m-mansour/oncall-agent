#  Sentinel

> An AI-powered on-call engineer that monitors your systems, diagnoses incidents, and resolves them autonomously — so your engineers sleep through the night.

---

## The Problem

When a production system crashes at 3 AM, someone gets paged. They wake up groggy, hunt through runbooks, figure out the fix, and lose hours of sleep — for an incident that follows the same pattern every time.

**Sentinel fixes this.**

---

## What Sentinel Does

Sentinel is a background agent that runs 24/7 alongside your infrastructure. The moment an alert fires:

1. **Receives the alert** via webhook from your monitoring stack (PagerDuty, Grafana, etc.)
2. **Diagnoses the root cause** using an AI agent powered by LLaMA 3.3
3. **Decides severity** — should a human be woken up, or can this wait?
4. **Sends an instant Slack alert** for critical incidents that need human attention
5. **Generates a morning report** posted to Slack — engineers wake up informed, not panicked

### Without Sentinel
```
2:47 AM — Alert fires
2:49 AM — Engineer gets paged
2:56 AM — Engineer wakes up, opens laptop
3:04 AM — Finds runbook, figures out the fix
3:18 AM — Incident resolved (31 minutes of downtime)
```

### With Sentinel
```
2:47 AM — Alert fires → Sentinel diagnoses instantly
2:49 AM — Sentinel posts to Slack with full diagnosis
9:00 AM — Engineer reads morning report over coffee
```

---

## Architecture

```
Alert (webhook)
      ↓
 FastAPI Server
      ↓
  AI Agent (LLaMA 3.3 via Groq)
      ↓
  ┌───────────────────────────┐
  │  Diagnosis + Severity     │
  │  Root cause analysis      │
  │  Action recommendation    │
  └───────────────────────────┘
      ↓
  Slack Notification
  (instant alert or morning report)
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python + FastAPI |
| AI Agent | LLaMA 3.3 70B via Groq |
| Notifications | Slack Webhooks |
| Alert Ingestion | REST Webhook |
| Environment | python-dotenv |

---

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/abdelrahman-m-mansour/oncall-agent.git
cd oncall-agent
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install fastapi uvicorn groq python-dotenv httpx
```

### 4. Set up environment variables
Create a `.env` file in the root directory:
```
GROQ_API_KEY=your_groq_api_key
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/your/webhook/url
```

### 5. Run Sentinel
```bash
uvicorn main:app --reload
```

Sentinel is now live at `http://localhost:8000`

---

## API Endpoints

### Send an alert
```bash
POST /alert
```
```json
{
  "service": "payments-api",
  "alert": "high_latency",
  "severity": "critical",
  "details": "p99 latency jumped from 120ms to 4200ms"
}
```

**Response:**
```json
{
  "time": "2026-06-29 02:47:00",
  "service": "payments-api",
  "alert": "high_latency",
  "severity": "critical",
  "diagnosis": {
    "root_cause": "Database connection pool exhaustion",
    "confidence": "high",
    "immediate_action": "Restart connection pool",
    "recommended_fix": "Increase pool size and add connection leak detection",
    "should_wake_human": true,
    "reason": "Critical production service with data integrity risk"
  }
}
```

### Get the morning report
```bash
GET /report
```
Returns all incidents from the current session and posts a summary to Slack.

### Health check
```bash
GET /
```

---

## Example Slack Alerts

**Critical incident (human needed):**
```
🚨 CRITICAL INCIDENT — Human needed
Service: payments-api
Alert: high_latency
Root cause: Database connection pool exhaustion
Action needed: Restart connection pool immediately
```

**Auto-resolved (no human needed):**
```
✅ Incident auto-resolved — No action needed
Service: email-service
Alert: high_memory
Root cause: Temporary memory spike during batch job
Fix applied: Monitoring — resolved itself within threshold
```

---

## Roadmap

- [x] Alert ingestion via webhook
- [x] AI-powered root cause diagnosis
- [x] Severity classification (wake human vs. handle quietly)
- [x] Real-time Slack notifications
- [x] Morning incident report
- [ ] Runbook integration (Notion/Confluence via MCP)
- [ ] Autonomous actions (restart services, rollback deploys)
- [ ] Persistent incident memory across sessions
- [ ] Web dashboard for incident history
- [ ] Multi-service support with custom runbooks

---

## About

Built by **Abdelrahman Mansour** as a demonstration of agentic AI systems using the Anthropic ecosystem.

Certificates completed:
- Claude 101
- Claude Platform 101
- Claude with the Anthropic API
- Claude Code in Action
- Introduction to Model Context Protocol
- Model Context Protocol: Advanced Topics
- Introduction to Agent Skills
- Introduction to Subagents

---

*Sentinel — built so engineers can sleep.*
