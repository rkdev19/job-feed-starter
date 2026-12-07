# job-feed-starter (Beep hiring task, backend track)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed and exposes `search()`.

```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q            # 7 tests: 3 original + 4 for search/endpoint
python app.py        # http://localhost:8000/jobs?city=Pune&q=analyst
```

`GET /jobs` params: `city` (aliases ok: bangalore, gurgaon…), `q` (substring of title, case-insensitive), `fresher` (default `true`). Returns JSON sorted newest first.

Deploy: import the repo on Vercel; it detects Flask from `app.py` automatically. See `NOTES.md` for what changed.
