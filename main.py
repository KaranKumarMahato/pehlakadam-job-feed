from pathlib import Path
from fastapi import FastAPI, Query
from jobfeed.feed import load, search

app = FastAPI(title="Pehla Kadam Fresher Job Feed API")

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Job Feed API is running. Visit /docs or /jobs?city=Pune&q=analyst",
    }


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(default=None, description="Filter by city (e.g. Pune, Bengaluru)"),
    q: str | None = Query(default=None, description="Filter by role keyword (e.g. analyst)"),
    fresher_only: bool = Query(default=True, description="Only include fresher-friendly roles (<= 1 yr min exp)"),
):
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)