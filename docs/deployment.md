# Cloud Deployment Guide

## Provider summary

| Component | Provider | Free-tier URL pattern |
|---|---|---|
| PostgreSQL | Neon | (internal — no public URL) |
| Backend API | Render | `https://thisskat-api.onrender.com` |
| Streamlit dashboard | Streamlit Community Cloud | `https://thisskat.streamlit.app` |
| Frontend | Vercel | `https://thisskat.vercel.app` |

---

## Step 1: Neon (database)

1. Sign up at [neon.tech](https://neon.tech) with GitHub.
2. Create a project named **thisskat**.
3. Region: US East 1 (closest free option to São Paulo).
4. In the Neon dashboard → **Connection Details** → copy the connection string.
   It looks like: `postgresql://user:pass@ep-xxx.us-east-1.aws.neon.tech/neondb?sslmode=require`
5. Save it — you will paste it into Render and Streamlit Cloud in the next steps.

> The backend's `db.py` automatically normalizes `postgresql://` to `postgresql+asyncpg://`
> and converts `?sslmode=require` to `?ssl=true`, so paste the string exactly as Neon provides it.

---

## Step 2: Render (backend)

1. Sign up at [render.com](https://render.com) with GitHub.
2. **New → Web Service** → connect this repository.
3. Settings:
   - **Name**: `thisskat-api`
   - **Region**: Oregon (US West — closest free option)
   - **Branch**: `main`
   - **Root directory**: `backend`
   - **Runtime**: Docker
   - **Dockerfile path**: `./Dockerfile`
   - **Instance type**: Free
4. Under **Environment Variables**, add:

   | Key | Value |
   |---|---|
   | `DATABASE_URL` | *(Neon connection string from Step 1)* |
   | `JWT_SECRET` | *(generate a 32-char random string)* |
   | `JWT_ALG` | `HS256` |
   | `CORS_ORIGINS` | `https://thisskat.vercel.app,https://thisskat.streamlit.app` |

5. Click **Create Web Service**. First build takes ~5 minutes.
6. After deploy, verify: `https://thisskat-api.onrender.com/api/v1/health`
   Expected response: `{"status":"ok"}`
7. Seed the demo users via Render's **Shell** tab:
   ```sh
   python -m app.seed
   ```

---

## Step 3: Streamlit Community Cloud

1. Sign up at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. **New app** → pick this repo → branch `main` → main file `streamlit_app.py`.
3. **Advanced settings → Secrets** → paste (fill in real values):
   ```toml
   JWT_SECRET = "<same value used in Render>"
   JWT_ALG = "HS256"
   DATABASE_URL = "<Neon connection string from Step 1>"
   FRONTEND_BASE_URL = "https://thisskat.vercel.app"
   ```
4. Under **Advanced settings → Custom subdomain**: set `thisskat` to get `thisskat.streamlit.app`.
5. Click **Deploy**.

> See `.streamlit/secrets.example.toml` for the complete list of required secrets.

---

## Step 4: Vercel (frontend)

1. Sign up at [vercel.com](https://vercel.com) with GitHub.
2. **New Project** → import this repository.
3. Settings:
   - **Framework preset**: Other
   - **Root directory**: `frontend`
   - **Build command**: *(leave empty — static files)*
   - **Output directory**: `.`
4. Click **Deploy**.
5. In **Project Settings → Domains**, claim the subdomain `thisskat` to get `thisskat.vercel.app`.

---

## Step 5: Update production URLs (if your subdomains differ)

If any deployed URL differs from the defaults in `frontend/js/config.js`, edit that file:

```js
export const CONFIG = {
    API_BASE_URL: isLocal
        ? 'http://localhost:8001/api/v1'
        : 'https://YOUR-RENDER-URL/api/v1',     // ← update here
    STREAMLIT_BASE_URL: isLocal
        ? 'http://localhost:8502'
        : 'https://YOUR-STREAMLIT-URL',          // ← update here
};
```

Then `git push` — Vercel redeploys automatically.

---

## Step 6: Warm-up before demo

Render's free tier sleeps after 15 minutes of inactivity. Before a live demo or screen recording:

1. Visit `https://thisskat-api.onrender.com/api/v1/health` — wait ~45 seconds for cold start.
2. Visit `https://thisskat.streamlit.app` — also has a cold start (~30 seconds).
3. Visit `https://thisskat.vercel.app/index.html` — instant (Vercel doesn't sleep).

Total warm-up: ~2 minutes. After that, everything responds quickly for ~15 minutes.

---

## Local development

Local dev is unchanged. The frontend auto-detects `localhost` and uses local URLs.

For Streamlit locally, create `.streamlit/secrets.toml` (gitignored) with local values:

```toml
JWT_SECRET = "changeme"
JWT_ALG = "HS256"
DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/thisskat"
FRONTEND_BASE_URL = "http://localhost:5500"
```

Then run: `streamlit run streamlit_app.py`

See `.streamlit/secrets.example.toml` for the full template.

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| CORS error in browser console | Render `CORS_ORIGINS` missing Vercel URL | Add `https://thisskat.vercel.app` to `CORS_ORIGINS` in Render env vars |
| 401 Unauthorized in Streamlit | JWT_SECRET mismatch | Ensure Render and Streamlit Cloud use the same `JWT_SECRET` value |
| Database connection error | Neon connection string wrong or rotated | Re-copy connection string from Neon dashboard; Neon can rotate on idle |
| "Application failed to start" in Render | Migration failure | Check Render logs → **Logs** tab; run `alembic upgrade head` manually in Shell |
| Streamlit shows "Session not found" | Token expired or wrong JWT_SECRET | Log out, log in again from the frontend |
