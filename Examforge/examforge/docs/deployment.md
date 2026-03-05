# Deployment Guide

## Frontend → Vercel

1. Push code to GitHub
2. Go to vercel.com → New Project → Import your repo
3. Set **Root Directory** to `frontend`
4. Add environment variables:
   - `NEXT_PUBLIC_API_URL` = your Render backend URL

```bash
# Or via CLI
npm i -g vercel
cd frontend
vercel --prod
```

## Backend → Render

1. Go to render.com → New → Web Service
2. Connect GitHub repo
3. Settings:
   - **Root Directory**: `backend`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Add environment variables:
   - `DATABASE_URL` = your PostgreSQL URL
   - `SECRET_KEY` = random 64-char string
   - `ANTHROPIC_API_KEY` = your API key
   - `ALLOWED_ORIGINS` = your Vercel frontend URL

## Database → Render PostgreSQL

1. Render → New → PostgreSQL
2. Copy the **Internal Database URL** for backend DATABASE_URL
3. Copy the **External Database URL** for local development

## Post-deployment

After first deploy:
1. SSH into backend or use Render Shell
2. Run: `python -m app.db.seed` to populate sample data
