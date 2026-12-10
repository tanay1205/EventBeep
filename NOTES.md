# NOTES

- **Broke:** `normalize_city` looked up aliases case-sensitively ("Bangalore", "PUNE" slipped through); `min_years` took the *last* number, so "0-2 yrs" counted as 2 and freshers vanished.
- **Broke:** `dedupe` compared raw strings, so "DATA ANALYST"/"pune" and `?utm_source=feed` copies survived. It also ran *before* the fresher filter on company+title+city only, so a "2+ years" post could hide a real fresher post (e.g. J125).
- **Changed:** case-insensitive aliases + whitespace trim; `min_years` uses `min()`; dedupe key is normalized company+title+city+experience, plus canonical URL (query string stripped); `fresher_feed` filters first, then dedupes.
- **Added:** `search(jobs, city, role_contains, fresher_only)` sorted newest first, served by `app.py` (stdlib only) as `GET /jobs?city=Pune&q=analyst` (`fresher_only=false` for all). Extra tests in `tests/test_search.py`.
- **Bonus (frontend):** `/` serves `static/index.html`, a mobile-first page with city filter + search box that calls `/jobs`.
- **Threw away:** Flask/FastAPI (not worth a dependency for one route); deduping on URL alone (would keep case/city-alias copies); kept the "Navi Mumbai -> Mumbai" alias as given, though it is debatable.
