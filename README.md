# Reddit Hot Alert Bot

`reddit-hot-alert-bot` monitors public Reddit discussions across selected subreddits, aggregates hot posts through the official Reddit OAuth API, detects keyword spikes and unusual post momentum, and emits a daily markdown + JSON report plus optional Slack alerts.

This repository is designed to be public and reviewable for Reddit app registration. It uses official OAuth endpoints, reads only public subreddit listings, and does not automate posting, voting, commenting, or account impersonation.

## Why This Helps Redditors

- Surfaces emerging discussions across multiple subreddits faster than manual tab switching.
- Lets users track custom keywords and communities relevant to their interests.
- Produces traceable alerts with source links instead of black-box recommendations.
- Keeps the workflow read-only and transparent.

## Features

- Official Reddit OAuth integration using either `client_credentials` or `script` credentials.
- Multi-subreddit hot-post collection.
- Keyword frequency aggregation and spike detection against a rolling baseline.
- Momentum scoring using post score, comments, age, and keyword hits.
- Markdown + JSON report generation for daily review.
- Optional Slack alert delivery.
- GitHub Actions workflow for unattended daily runs.

## Project Structure

```text
reddit-hot-alert-bot/
├── .github/workflows/daily_monitor.yml
├── docs/reddit-app-registration.md
├── src/reddit_hot_alert_bot/
│   ├── __init__.py
│   ├── __main__.py
│   ├── alerts.py
│   ├── analysis.py
│   ├── collector.py
│   ├── config.py
│   ├── main.py
│   ├── models.py
│   ├── reddit_api.py
│   └── reporting.py
├── tests/test_analysis.py
├── .env.example
├── pyproject.toml
└── README.md
```

## Architecture

1. `reddit_api.py`
   Uses the official token endpoint and `oauth.reddit.com` listing endpoints.
2. `collector.py`
   Pulls `hot` posts from configured subreddits.
3. `analysis.py`
   Scores posts, counts keywords, and compares against rolling history.
4. `reporting.py`
   Writes `report.md`, `report.json`, `posts.json`, and `metadata.json`.
5. `alerts.py`
   Sends Slack webhook alerts when configured.

## Local Setup

```bash
cd /Users/haydenwang/codes/reddit-hot-alert-bot
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Set at least:

- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET`
- `REDDIT_USER_AGENT`
- `MONITORED_SUBREDDITS`

If you want to use `script` authentication instead of read-only `client_credentials`, also set:

- `REDDIT_USERNAME`
- `REDDIT_PASSWORD`

## Run

```bash
python -m reddit_hot_alert_bot
```

Outputs are written to `runs/<timestamp>/`.

## Example Output

- `runs/20260425-010203Z/report.md`
- `runs/20260425-010203Z/report.json`
- `runs/20260425-010203Z/posts.json`
- `runs/20260425-010203Z/metadata.json`

## GitHub Actions

The included workflow runs daily and can also be triggered manually.

Required repo secrets:

- `REDDIT_CLIENT_ID`
- `REDDIT_CLIENT_SECRET`
- `REDDIT_USER_AGENT`

Optional repo secrets:

- `REDDIT_USERNAME`
- `REDDIT_PASSWORD`
- `ALERT_SLACK_WEBHOOK_URL`
- `MONITORED_SUBREDDITS`
- `MONITORED_KEYWORDS`

## Compliance Notes

- Read-only monitoring only.
- No automated posting, commenting, voting, or DMs.
- Uses Reddit OAuth with explicit credentials.
- Produces traceable, source-linked reports.
- Public repository intended for review by Reddit app reviewers.

## App Registration Support

Use [docs/reddit-app-registration.md](docs/reddit-app-registration.md) as the submission draft for Reddit app registration. Update the repository URL after pushing this project to GitHub.
