# Help-center → Gemini File Search sync

Scrapes help-center articles to Markdown, loads them into a Gemini File Search store through the API, and re-syncs once a day, uploading only what changed.

## Setup
```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements-dev.txt
copy my_bot\.env.sample my_bot\.env                  # then fill in API_KEY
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
- Render Cron Job from `render.yaml` (Docker, `0 2 * * *` UTC, secret `API_KEY`).
- Job logs: https://dashboard.render.com/cron/crn-dcinm8gu01pc73fu67a0/logs
- Last run:

```
2026-12-19T02:00:19.54452163Z ==> Cron job run started
2026-12-19T02:01:11.06085435Z updated articles/6091289267475-how-to-use-the-matterport-app.md
2026-12-19T02:01:16.039722498Z updated articles/360060919453-how-to-use-the-zendesk-app.md
2026-12-19T02:01:20.659591017Z updated articles/360049159814-how-to-use-the-walls-io-app.md
2026-12-19T02:01:25.517722482Z updated articles/360046859534-how-to-use-the-twitch-app.md
2026-12-19T02:01:25.517742623Z added=0 updated=4 skipped=395 removed=0 chunks≈11
2026-12-19T02:01:31.312974962Z ==> Cron job run finished successfully
```

## Assistant answer
![Answer to "How do I add a YouTube video?"](docs/answer.png)

## Chunking
Whitespace chunking, **300 tokens per chunk with 40 tokens overlap**. Support articles are short
(median ≈ 680 words), so most split into ~3 chunks — roughly one section each — which keeps
retrieval precise instead of matching a whole article. The overlap keeps a step list together
when it crosses a chunk boundary. The Gemini API does not report chunk counts, so the logged
`chunks≈` is an estimate using the same formula (words used as a proxy for tokens).