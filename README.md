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
2026-12-18T18:28:05.378551484Z ==> Deploying...
2026-12-18T18:28:05.764288541Z ==> Your service is live 🎉
2026-12-18T18:29:06.191622216Z ==> Cron job run started
2026-12-18T18:29:37.044390555Z added articles/35184720136595-how-to-install-a-root-certificate-and-display-an-internal-website-on-screens.md
...
2026-12-18T18:53:55.942823633Z added articles/360016382473-how-to-use-the-website-app-and-display-urls-on-optisigns.md
2026-12-18T18:53:55.942845984Z added=344 updated=0 skipped=55 removed=0 chunks≈1150
2026-12-18T18:53:59.189590913Z ==> Cron job run finished successfully
```

## Assistant answer
![Answer to "How do I add a YouTube video?"](docs/answer.png)

## Chunking
Whitespace chunking, **300 tokens per chunk with 40 tokens overlap**. Support articles are short
(median ≈ 680 words), so most split into ~3 chunks — roughly one section each — which keeps
retrieval precise instead of matching a whole article. The overlap keeps a step list together
when it crosses a chunk boundary. The Gemini API does not report chunk counts, so the logged
`chunks≈` is an estimate using the same formula (words used as a proxy for tokens).