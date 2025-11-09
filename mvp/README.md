# PhishGuard MVP

Endpoints (via FastAPI in `mvp/api/main.py`):
- POST `/api/select-email`
- POST `/api/event`
- POST `/api/assign-learning`
- GET `/api/schedule/daily`
- GET `/health`

Content:
- Templates: `mvp/templates/*.md` (YAML frontmatter + Markdown body)
- Modules: `mvp/modules/*.md`

Data (JSON for MVP):
- Users: `mvp/data/users.json`
- Telemetry: `mvp/data/telemetry.json`
- Assignments: `mvp/data/assignments.json`

Environment:
- Real .env: `/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env`
- Example: `mvp/.env.example`

Run API:
```bash
python -m mvp.api.main
```
