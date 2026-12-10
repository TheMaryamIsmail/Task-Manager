# TaskFlow CI/CD Studio — Full-Stack FastAPI + Jinja2

An advanced full-stack **FastAPI + Jinja2** task management dashboard with self-contained local vector media assets (`/media`), automated linting (`flake8`), and full integration testing (`pytest`) via **GitHub Actions**.

## Project Structure
```text
fastapi-task-manager-ci-cd-v2/
├── .github/
│   └── workflows/
│       └── ci-pipeline.yml     # GitHub Actions CI/CD workflow
├── media/                      # Self-contained offline SVG graphics & icons
│   ├── hero-banner.svg
│   ├── icon-check.svg
│   ├── icon-pending.svg
│   ├── icon-trash.svg
│   ├── icon-pipeline.svg
│   └── empty-tasks.svg
├── templates/
│   └── index.html              # Single-file Jinja2 Glassmorphism UI (HTML/CSS/JS)
├── main.py                     # FastAPI backend + Jinja2 & StaticFiles mount
├── test_main.py                # 8 automated tests (UI, Media, API & Validation)
├── requirements.txt            # Project dependencies
└── README.md                   # Documentation
```

## Run Locally
```bash
pip install -r requirements.txt
uvicorn main:app --reload
```
Open `http://127.0.0.1:8000` in your browser.

## Run Automated Tests
```bash
pytest -v
```
