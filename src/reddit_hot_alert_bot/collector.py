from __future__ import annotations

from reddit_hot_alert_bot.config import AppConfig
from reddit_hot_alert_bot.models import RedditPost
from reddit_hot_alert_bot.reddit_api import RedditAPI


def collect_posts(api: RedditAPI, config: AppConfig) -> list[RedditPost]:
    posts: list[RedditPost] = []
    seen_ids: set[str] = set()
    for subreddit in config.monitored_subreddits:
        for post in api.fetch_hot_posts(subreddit, config.post_limit):
            if not post.post_id or post.post_id in seen_ids or post.stickied:
                continue
            seen_ids.add(post.post_id)
            posts.append(post)
    return posts
