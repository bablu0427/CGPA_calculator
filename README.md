# CGPA Calculator & Academic Portfolio System

A pure Django project (no React/Vite). Dark/light theme, glassmorphism dashboard,
marksheet system, analytics with Chart.js, AI-style predictions, PDF export.

## Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000

## Apps
- `users` — registration, login, profile
- `academics` — semesters, subjects, marksheet, PDF export
- `analytics_app` — charts, weak subject detection, AI predictions

## Features
- SGPA / CGPA auto-calculation
- Multiple semesters (1-1, 1-2, 2-1, ...)
- Marksheet with internal/external marks → grade → grade points
- PASS/FAIL & backlog detection
- Chart.js analytics
- AI: future CGPA prediction, required grades, suggestions
- PDF marksheet export (ReportLab)
- Dark/Light theme toggle
- Per-user data isolation
