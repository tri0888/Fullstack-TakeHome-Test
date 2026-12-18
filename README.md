# Help-center → Gemini File Search sync

Scrapes help-center articles to Markdown, loads them into a Gemini File Search store through the API, and re-syncs once a day, uploading only what changed.

## Setup
```bash
python -m venv .venv && .venv\Scripts\activate      # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
copy my_bot\.env.sample my_bot\.env                  # then fill in GEMINI_API_KEY
```

## Run locally
| Command | What it does |
|---|---|
| `python main.py` | Daily job: scrape → compare → upload delta → log counts. `MAX_ARTICLES=N` limits the run. |
| `python -m scraping.main` | Scrape only, writes `articles/<id>-<slug>.md` |
| `python -m my_bot.main "How do I add a YouTube video?"` | Ask the assistant, prints answer + sources |
| `python -m pytest -q` | Tests (offline, fake client) |
| `docker build -t takehome . && docker run --rm -e API_KEY=... takehome` | Runs the job once, exits 0 |
## Daily job
Render Cron Job from `render.yaml` (Docker, `0 2 * * *` UTC, secret `API_KEY`).
Job logs: <!-- TODO: link to the Render run --> · Last run:
```
<!-- TODO: paste the summary line from the latest run -->
```

## Assistant answer
<!-- TODO: docs/answer.png -->
![Answer to "How do I add a YouTube video?"](docs/answer.png)
