# Consent-Driven Health Data (No Docker Version)

This version contains only:
- `backend/` (FastAPI)
- `frontend/` (Next.js)

## Run Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Make sure Postgres and Redis are running locally:
- Postgres: localhost:5432, db=consentdb, user=postgres, password=postgres
- Redis: localhost:6379

## Initialize database
```bash
python backend/init_db.py
```

## Run Frontend
```bash
cd frontend
npm install
npm run dev
```

Frontend at http://localhost:3000  
Backend at http://localhost:8000
