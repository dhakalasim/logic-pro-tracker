# logic-pro-tracker

Spend 2 to 4 hours learning Logic Pro every day — and check it off. A yearly
calendar laid out like a DAW arrangement view: one track per month, one
cell per day.

**Stack:** Angular (frontend) · FastAPI (backend) · Postgres (database)

## Layout

```
backend/    FastAPI app, SQLAlchemy models, Postgres access — app/
frontend/   Angular app — src/app/
docker-compose.yml   Postgres only
```

## Run it locally

**1. Database** (Postgres in Docker, host port `5434`):

```bash
docker compose up -d db
```

**2. Backend** (FastAPI, port `8030`):

```bash
cd backend
python3.12 -m venv .venv        # needs 3.10+; avoid 3.14, some deps lack wheels for it yet
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8030
```

Tables are created automatically on startup. To point at a different
Postgres instance, copy `.env.example` to `.env` and edit `DATABASE_URL`.

**3. Frontend** (Angular, port `4210`):

```bash
cd frontend
npm install
npx ng serve --port 4210
```

Open http://localhost:4210. The dev server proxies `/api` to the
backend (see `proxy.conf.json`), so no CORS setup is needed in dev.

## Deployment

Live at **https://logic-pro-tracker.vercel.app**, backed by
**https://logic-pro-tracker-api.vercel.app**. Two separate Vercel projects:

- `logic-pro-tracker` — the Angular app (`frontend/`). `vercel.json` sets
  the output directory and rewrites `/api/*` to the backend project, so
  the browser only ever talks to one origin.
- `logic-pro-tracker-api` — the FastAPI app (`backend/`), running as a
  Python serverless function via `backend/api/index.py`. Uses the same
  Neon Postgres instance as `personal-gym-schedule-api` (separate table,
  shared free-tier database) — connected through Vercel's Neon
  integration, which injects `DATABASE_URL`.

To redeploy after changes:

```bash
cd backend && vercel deploy --prod --yes
cd frontend && npx ng build && vercel deploy --prod --yes
```

Redeploy the backend first if a change affects both, since the frontend's
`vercel.json` rewrite points at the backend's production URL.

## Notes

- Ports (`5434`, `8030`, `4210`) were picked to avoid clashing with other
  projects already running on this machine. Change them freely in
  `docker-compose.yml`, `backend/.env`, and `frontend/proxy.conf.json`
  (plus `cors_origins` in `backend/app/config.py`) if you'd rather use
  the defaults (`5432`, `8000`, `4200`).
- A day only counts once it's checked — future dates are disabled in
  the UI and rejected by the API.
- Streaks are computed across all recorded days, independent of which
  year is currently on screen.
- The backend runs in UTC on Vercel but "today" should follow the
  visitor, not the server. The frontend sends its local date as a
  `?today=` query param on every request; the API uses that when
  present and only falls back to the server's own UTC date otherwise.
