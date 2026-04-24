from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class RedditPost:
    subreddit: str
    post_id: str
    title: str
    author: str
    permalink: str
    url: str
    selftext: str
    score: int
    comments: int
    upvote_ratio: float
    created_utc: float
    over_18: bool
    stickied: bool
    keyword_hits: list[str] = field(default_factory=list)
    momentum_score: float = 0.0


@dataclass(slots=True)
class KeywordSpike:
    keyword: str
    current_count: int
    historical_average: float
    spike_factor: float


@dataclass(slots=True)
class AnalysisResult:
    posts: list[RedditPost]
    top_posts: list[RedditPost]
    keyword_counts: dict[str, int]
    keyword_spikes: list[KeywordSpike]
    summary_lines: list[str]
