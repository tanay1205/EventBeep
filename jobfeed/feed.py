"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join((city or "").split())          # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

def _norm(s):
    return " ".join(str(s or "").split()).lower()

def _canonical_url(url):
    """Drop query string/fragment (utm_* etc.) and trailing slash."""
    if not url:
        return ""
    p = urlsplit(url.strip())
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), "", ""))

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (+ experience),
    compared case-insensitively, or the same URL once tracking params are stripped."""
    seen_keys, seen_urls, out = set(), set(), []
    for j in jobs:
        k = (_norm(j.get("company")), _norm(j.get("title")),
             normalize_city(j.get("city", "")).lower(), _norm(j.get("experience")))
        u = _canonical_url(j.get("url"))
        if k in seen_keys or (u and u in seen_urls):
            continue
        seen_keys.add(k)
        if u:
            seen_urls.add(u)
        out.append(j)
    return out

def fresher_feed(jobs):
    # Filter first, then dedupe, so a senior post can never hide a fresher one.
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe([j for j in jobs if is_fresher(j)])]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter the cleaned feed by city (alias/case-insensitive) and a title substring.
    Returns a new list sorted newest first (posted_on desc)."""
    base = jobs if not fresher_only else [j for j in jobs if is_fresher(j)]
    results = [dict(j, city=normalize_city(j.get("city", ""))) for j in dedupe(base)]
    if city and city.strip():
        want = normalize_city(city).lower()
        results = [j for j in results if j["city"].lower() == want]
    if role_contains and role_contains.strip():
        q = _norm(role_contains)
        results = [j for j in results if q in _norm(j.get("title"))]
    return sorted(results, key=lambda j: (j.get("posted_on", ""), j.get("id", "")), reverse=True)
