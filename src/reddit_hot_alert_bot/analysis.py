from __future__ import annotations

import json
import math
import re
import time
from pathlib import Path

from reddit_hot_alert_bot.config import AppConfig
from reddit_hot_alert_bot.models import AnalysisResult, KeywordSpike, RedditPost


TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]{1,}")


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def score_post(post: RedditPost, monitored_keywords: list[str]) -> float:
    age_hours = max((time.time() - post.created_utc) / 3600.0, 0.1)
    keyword_hits = keyword_matches(post, monitored_keywords)
    score = (
        (post.score * 1.0)
        + (post.comments * 2.5)
        + (post.upvote_ratio * 100.0)
        + (len(keyword_hits) * 80.0)
        - (math.log(age_hours + 1.0) * 40.0)
    )
    post.keyword_hits = keyword_hits
    post.momentum_score = round(score, 2)
    return post.momentum_score


def keyword_matches(post: RedditPost, monitored_keywords: list[str]) -> list[str]:
    haystack = set(tokenize(f"{post.title} {post.selftext}"))
    return [keyword for keyword in monitored_keywords if keyword.lower() in haystack]


def build_keyword_counts(posts: list[RedditPost]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for post in posts:
        for token in set(tokenize(f"{post.title} {post.selftext}")):
            counts[token] = counts.get(token, 0) + 1
    return counts


def load_history(history_path: Path) -> dict[str, list[int]]:
    if not history_path.exists():
        return {}
    return json.loads(history_path.read_text())


def update_history(history: dict[str, list[int]], keyword_counts: dict[str, int], limit: int = 14) -> dict[str, list[int]]:
    next_history = {key: list(values) for key, values in history.items()}
    for keyword, count in keyword_counts.items():
        series = next_history.setdefault(keyword, [])
        series.append(count)
        if len(series) > limit:
            del series[0 : len(series) - limit]
    return next_history


def detect_keyword_spikes(
    keyword_counts: dict[str, int],
    history: dict[str, list[int]],
    config: AppConfig,
) -> list[KeywordSpike]:
    spikes: list[KeywordSpike] = []
    for keyword in config.monitored_keywords:
        current = keyword_counts.get(keyword.lower(), 0)
        past = history.get(keyword.lower(), [])
        average = sum(past) / len(past) if past else 0.0
        if current < config.keyword_spike_min_count:
            continue
        if average == 0.0:
            spike_factor = float(current)
        else:
            spike_factor = current / average
        if average == 0.0 or spike_factor >= config.keyword_spike_factor:
            spikes.append(
                KeywordSpike(
                    keyword=keyword.lower(),
                    current_count=current,
                    historical_average=round(average, 2),
                    spike_factor=round(spike_factor, 2),
                )
            )
    spikes.sort(key=lambda item: (item.spike_factor, item.current_count), reverse=True)
    return spikes


def analyze_posts(posts: list[RedditPost], config: AppConfig, history_path: Path) -> tuple[AnalysisResult, dict[str, list[int]]]:
    for post in posts:
        score_post(post, config.monitored_keywords)

    ranked = sorted(posts, key=lambda post: post.momentum_score, reverse=True)
    top_posts = [
        post
        for post in ranked
        if post.score >= config.hot_post_min_score or post.comments >= config.hot_post_min_comments or post.keyword_hits
    ][:10]

    keyword_counts = build_keyword_counts(posts)
    history = load_history(history_path)
    keyword_spikes = detect_keyword_spikes(keyword_counts, history, config)
    next_history = update_history(history, keyword_counts)

    summary_lines = [
        f"Collected {len(posts)} posts across {len(config.monitored_subreddits)} subreddits.",
        f"Identified {len(top_posts)} high-momentum posts.",
        f"Detected {len(keyword_spikes)} keyword spikes.",
    ]

    return (
        AnalysisResult(
            posts=posts,
            top_posts=top_posts,
            keyword_counts=keyword_counts,
            keyword_spikes=keyword_spikes,
            summary_lines=summary_lines,
        ),
        next_history,
    )
