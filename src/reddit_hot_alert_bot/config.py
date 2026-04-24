from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _split_csv(value: str, default: list[str]) -> list[str]:
    raw = value.strip()
    if not raw:
        return default
    return [item.strip() for item in raw.split(",") if item.strip()]


@dataclass(slots=True)
class AppConfig:
    reddit_client_id: str
    reddit_client_secret: str
    reddit_user_agent: str
    reddit_username: str
    reddit_password: str
    monitored_subreddits: list[str]
    monitored_keywords: list[str]
    post_limit: int
    hot_post_min_score: int
    hot_post_min_comments: int
    keyword_spike_min_count: int
    keyword_spike_factor: float
    alert_slack_webhook_url: str
    output_root: Path
    state_root: Path


def load_config() -> AppConfig:
    client_id = os.environ.get("REDDIT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("REDDIT_CLIENT_SECRET", "").strip()
    user_agent = os.environ.get("REDDIT_USER_AGENT", "").strip()
    if not client_id or not client_secret or not user_agent:
        raise ValueError(
            "Missing required Reddit credentials. Set REDDIT_CLIENT_ID, "
            "REDDIT_CLIENT_SECRET, and REDDIT_USER_AGENT."
        )

    return AppConfig(
        reddit_client_id=client_id,
        reddit_client_secret=client_secret,
        reddit_user_agent=user_agent,
        reddit_username=os.environ.get("REDDIT_USERNAME", "").strip(),
        reddit_password=os.environ.get("REDDIT_PASSWORD", "").strip(),
        monitored_subreddits=_split_csv(
            os.environ.get("MONITORED_SUBREDDITS", ""),
            ["all", "askreddit", "technology", "news", "worldnews", "science", "programming"],
        ),
        monitored_keywords=_split_csv(
            os.environ.get("MONITORED_KEYWORDS", ""),
            ["ai", "openai", "launch", "security", "python"],
        ),
        post_limit=int(os.environ.get("POST_LIMIT", "25")),
        hot_post_min_score=int(os.environ.get("HOT_POST_MIN_SCORE", "500")),
        hot_post_min_comments=int(os.environ.get("HOT_POST_MIN_COMMENTS", "80")),
        keyword_spike_min_count=int(os.environ.get("KEYWORD_SPIKE_MIN_COUNT", "3")),
        keyword_spike_factor=float(os.environ.get("KEYWORD_SPIKE_FACTOR", "2.0")),
        alert_slack_webhook_url=os.environ.get("ALERT_SLACK_WEBHOOK_URL", "").strip(),
        output_root=Path(os.environ.get("OUTPUT_ROOT", "./runs")).expanduser().resolve(),
        state_root=Path(os.environ.get("STATE_ROOT", "./state")).expanduser().resolve(),
    )
