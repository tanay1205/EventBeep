# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed.
Run the tests: `pip install pytest && pytest -q`. Three tests fail today. See `ISSUE.md`.

## API
`python app.py` then open `http://localhost:8000/jobs?city=Pune&q=analyst`.
Open `http://localhost:8000/` for the mobile page (city filter + search).
Params: `city`, `q` (title contains), `fresher_only` (default `true`). Returns JSON, newest first.
