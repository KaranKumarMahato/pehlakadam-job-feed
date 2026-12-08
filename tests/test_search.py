from fastapi.testclient import TestClient
from jobfeed.feed import search
from main import app

client = TestClient(app)

SAMPLE_JOBS = [
    {"id": "1", "title": "Data Analyst", "company": "Acme", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-10"},
    {"id": "2", "title": "Senior Data Analyst", "company": "Beta", "city": "Pune", "experience": "3-5 years", "posted_on": "2026-11-25"},
    {"id": "3", "title": "Business Analyst", "company": "Gamma", "city": "bangalore", "experience": "Fresher", "posted_on": "2026-11-20"},
    {"id": "4", "title": "Junior Data Analyst", "company": "Delta", "city": "PUNE", "experience": "Internship", "posted_on": "2026-11-22"},
]


def test_search_filters_and_sorts_newest_first():
    res = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=True)
    assert [j["id"] for j in res] == ["4", "1"]
    assert all(j["city"] == "Pune" for j in res)


def test_search_city_alias_and_non_fresher_toggle():
    res_bengaluru = search(SAMPLE_JOBS, city="Bengaluru")
    assert [j["id"] for j in res_bengaluru] == ["3"]

    res_all_pune = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=False)
    assert [j["id"] for j in res_all_pune] == ["2", "4", "1"]


def test_api_get_jobs_endpoint():
    response = client.get("/jobs?city=Pune&q=analyst")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)