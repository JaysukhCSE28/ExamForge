# 🎯 ExamForge — AI-Powered Exam Simulator

A full-stack adaptive exam simulator for NEET & GATE preparation with AI-driven question generation, adaptive difficulty, and deep analytics.

## 🏗️ Architecture

```
examforge/
├── backend/          # FastAPI + PostgreSQL
├── frontend/         # Next.js 14 + TailwindCSS
├── scripts/          # DB seed, scraper runners
└── docs/             # API docs, deployment guides
```

## 🚀 Quick Start (Local Dev)

### Prerequisites
- Node.js 18+
- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### With Docker
```bash
docker-compose up --build
```

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env         # fill in your values
alembic upgrade head
python -m app.db.seed        # optional seed data
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
cp .env.local.example .env.local
npm run dev
```

## 🔑 Environment Variables

### Backend `.env`
```
DATABASE_URL=postgresql://user:pass@localhost:5432/examforge
SECRET_KEY=your-super-secret-jwt-key
ANTHROPIC_API_KEY=sk-ant-...
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### Frontend `.env.local`
```
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_APP_URL=http://localhost:3000
```

## 📦 Features

| Feature | Status |
|---|---|
| JWT Auth (signup/login) | ✅ |
| Question Database (MCQ/MSQ/NAT) | ✅ |
| NEET Pattern Generator | ✅ |
| GATE Pattern Generator | ✅ |
| Adaptive Difficulty Engine | ✅ |
| Real-time Exam Interface | ✅ |
| Analytics Dashboard | ✅ |
| AI Explanation Generator | ✅ |
| AI Question Generator | ✅ |
| Admin Dashboard | ✅ |
| PDF Question Scraper | ✅ |

## 🌐 Deployment

- **Frontend** → Vercel (`vercel deploy`)
- **Backend** → Render (see `docs/render-deploy.md`)
- **Database** → Render PostgreSQL or Supabase

## 📄 API Docs

After starting the backend, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
