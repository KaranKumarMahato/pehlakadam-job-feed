"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}


def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if not city:
        return ""
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (
            j.get("company", "").strip().lower(),
            j.get("title", "").strip().lower(),
            normalize_city(j.get("city", "")).lower(),
        )
        base_url = j.get("url", "").split("?")[0].strip().lower()
        if k in seen or (base_url and base_url in seen_urls):
            continue
        seen.add(k)
        if base_url:
            seen_urls.add(base_url)
        out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, normalize, deduplicate, and sort jobs newest first."""
    target_city = normalize_city(city).lower() if city and city.strip() else None
    role_query = role_contains.strip().lower() if role_contains and role_contains.strip() else None

    results = []
    for j in dedupe(jobs):
        if fresher_only and not is_fresher(j):
            continue

        norm_city = normalize_city(j.get("city", ""))
        if target_city and norm_city.lower() != target_city:
            continue

        if role_query and role_query not in j.get("title", "").lower():
            continue

        results.append(dict(j, city=norm_city))

    results.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return results