# BugPilot AI - Sprint 2 backend

## Setup (Python 3.10+)

```bash
cd bugpilot_backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

Open http://127.0.0.1:8000 for the app and http://127.0.0.1:8000/docs for interactive API documentation.

## API endpoints
- `GET /api/health`
- `GET /api/bugs`
- `POST /api/bugs`
- `GET /api/bugs/{bug_id}`
- `PATCH /api/bugs/{bug_id}/status`
- `POST /api/analyze` (keyword rules and token overlap; NOT real AI)

SQLite database `bugpilot.db` is created automatically. Data in the old standalone HTML localStorage is **not** automatically imported. Recreate a sample bug using the new UI. Do not use confidential workplace/customer defects.

## Limitations
Local portfolio demo only: no login, permissions, production deployment, or real AI model. Do not expose this server publicly. The API uses a fixed demo category and severity vocabulary and keeps status-change history.

## Quick API test
1. Create a bug in the Report Bug screen.
2. Return to Dashboard and open its ID.
3. Change Open to In Progress and click Save Status.
4. Refresh the browser and confirm the new status remains.
5. View `/docs` to test endpoints independently.
