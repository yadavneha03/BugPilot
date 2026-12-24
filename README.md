# BugPilot

**QA-focused defect reporting and rule-based triage | Independent Product Management portfolio project**

**Product owner:** Neha Yadav  
**Stage:** Working local MVP; external user validation pending  
**Stack:** HTML, CSS, JavaScript, Python, FastAPI, SQLAlchemy, SQLite

> **Important scope note:** The validated Sprint 2 application uses keyword rules for category/severity suggestions and token overlap for potential duplicate reports. It does **not** use a trained AI model. AI integration is a future experiment, not a demonstrated result.

## The problem

QA engineers need to report reproducible defects, look for existing issues, and agree on severity with developers. Unstructured reports and manual duplicate searches can add friction to triage. BugPilot explores a focused workflow that combines structured capture with reviewable suggestions.

**How might we reduce friction in reporting and reviewing bugs without removing human judgment from triage?**

## Who it's for

- **QA engineers:** Capture steps, expected/actual results, and environment; review potential duplicates.
- **Developers:** Read actionable defect reports and follow status changes.
- **Engineering leads:** Review backlog status and suggested severity.

These personas are hypotheses based on QA-domain experience, not validated interview personas.

## MVP features

| Feature | Current implementation |
| --- | --- |
| Structured bug reporting | Required title, description, reproduction steps, expected/actual results, environment |
| Bug dashboard | View created reports and open details |
| Bug status | Open, In Progress, Resolved, Closed |
| Activity history | Records creation and status changes |
| Persistence | FastAPI endpoints backed by SQLite via SQLAlchemy |
| Category/severity suggestions | **Rule-based demo**, not model predictions |
| Duplicate candidates | Basic token-overlap comparison, not semantic AI |
| Human review | Suggestions can be reviewed; users retain final responsibility |

**Limitations:** Local development only. No authentication, production authorization, Jira integration, or validated AI accuracy. Do not expose the development server publicly.

## Product decisions and trade-offs

1. **Structured reporting first.** Reproducibility matters before automation.
2. **Human review over automatic decisions.** Severity and duplicate candidates are suggestions, not final verdicts.
3. **Rules before AI.** An explainable, low-cost baseline allows the end-to-end workflow to be tested before investing in models.
4. **Defer integrations.** Jira synchronization, roles, and production safeguards need evidence of demand and additional engineering work.

The prioritization framework, assumptions, risks, roadmap, and evaluation plan are documented in the [Product Management case study](docs/BugPilot_PM_Case_Study.pdf) once the PDF is added to this repository.

## Architecture

```text
Browser UI (frontend.html)
       |
       v
FastAPI REST API (backend/main.py)
       |
       v
SQLAlchemy ORM
       |
       v
SQLite (local bugpilot.db)
```

## Run locally (Windows PowerShell)

**Prerequisite:** Python 3.10+.

```powershell
# Open a terminal in the project root
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn backend.main:app --reload
```

Open:
- **Application:** http://127.0.0.1:8000
- **Interactive API documentation:** http://127.0.0.1:8000/docs

The database is created automatically. If PowerShell blocks activation, check that `.venv\Scripts\Activate.ps1` exists before changing execution policy.

### API overview

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Health check |
| GET | `/api/bugs` | List bugs |
| POST | `/api/bugs` | Create a bug |
| GET | `/api/bugs/{bug_id}` | View one bug |
| PATCH | `/api/bugs/{bug_id}/status` | Update status |
| POST | `/api/analyze` | Rule-based analysis and potential matches |

## Try the demo

Use **synthetic data only**.

**Title:** Application crashes during UPI payment  
**Description:** The app closes after tapping Pay Now during UPI checkout on Android 14. The payment cannot be completed.

1. Open **Report Bug** and complete all six required fields.
2. Select **Analyze (demo rules)** and inspect the suggestions.
3. Select **Submit Bug** and open its generated ID.
4. Change status to **In Progress** and select **Save Status**.
5. Refresh the browser and confirm the change persists.

In a new database, there may be no duplicate candidate until more bugs are created. A similarity percentage is **word overlap, not a probability of duplication**.

## Tests

From the project root:

```powershell
python -m pytest -q tests/test_api.py
```

These tests cover health, bug creation, status updates, and validation. They are not a substitute for usability, security, or performance testing.

## Evidence and success metrics

**Completed:** PRD, interface concepts, local prototype, FastAPI/SQLite implementation, and creator-led bug creation/status testing.  
**Not yet completed:** External interviews, independent usability sessions, controlled before/after timing, or measured model accuracy.

| Pilot metric | Proposed target (not achieved) |
| --- | --- |
| Median triage time | 30% reduction vs. matched manual tasks |
| Duplicate precision@5 | At least 85% |
| Severity agreement | At least 80% |
| Task completion | At least 90% |
| Satisfaction | At least 4/5 |

## Roadmap

- **Now:** Polish README, record a repeatable demo, address UX defects.
- **Next:** Pilot with 5–8 consenting QA/developer participants using synthetic or authorized reports.
- **Later:** Evaluate semantic matching and LLM suggestions against the rule-based baseline.
- **Later:** Consider Jira integration and multi-user security if research supports them.

## Screenshots and case study

Add actual screenshots from the running local app to `screenshots/`, for example:

- `screenshots/dashboard.png`
- `screenshots/report-bug.png`
- `screenshots/analysis.png`
- `screenshots/bug-details.png`

Add the exported case study as `docs/BugPilot_PM_Case_Study.pdf`. Avoid screenshots containing personal or client information. These paths are placeholders until those files are committed.

## Security and responsible use

Do not commit `.venv/`, `bugpilot.db`, `.env`, credentials, API keys, or real company/client defect data. The `.gitignore` should exclude these files. This is a local portfolio demonstration, **not a production-ready service**.

---

**Neha Yadav** | Independent Product Management Portfolio Project  
Focus: Product discovery, MVP scoping, prioritization, technical execution, and evidence-based iteration.
