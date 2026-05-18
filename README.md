# THIS SKAT

Skat card game analytics platform. Academic project — UNIVESP Projeto Integrador.

## Prerequisites

- Docker & Docker Compose
- Python 3.11+

---

## 1. Start PostgreSQL

```bash
docker-compose up -d postgres
```

Postgres will be available on `localhost:5432` (user: `postgres`, pass: `postgres`, db: `thisskat`).

---

## 2. Run migrations

```bash
cd backend
cp .env.example .env   # first time only
alembic upgrade head
```

---

## 3. Start the backend

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

API available at `http://localhost:8001`.  
Health check: `curl http://localhost:8001/api/v1/health`

---

## 4. Serve the frontend

```bash
cd frontend
python -m http.server 5500
```

Open `http://localhost:5500/index.html` in your browser.

---

## 5. Run the Streamlit dashboard (alternative to browser dashboard)

```bash
# Install once (from repo root)
pip install -r requirements.txt

# Create local secrets file (first time only)
cp .streamlit/secrets.example.toml .streamlit/secrets.toml
# Edit .streamlit/secrets.toml — set JWT_SECRET to match backend/.env

# Run from project root
streamlit run streamlit_app.py --server.port 8502
```

Open `http://localhost:8502` — log in with the same credentials as the web app.

---

## Full stack via Docker

```bash
docker-compose up -d
```

Then serve the frontend separately as above (step 4).

---

## Documentation

- [Project context & conventions](CLAUDE.md)
- [Skat Online API integration feasibility research](docs/api-integration-research.md)
- [Cloud Deployment Guide](docs/deployment.md)
