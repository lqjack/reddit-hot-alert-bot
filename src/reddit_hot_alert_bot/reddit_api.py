from __future__ import annotations

import base64
import json
import time
import urllib.parse
import urllib.request
from typing import Any

from reddit_hot_alert_bot.config import AppConfig
from reddit_hot_alert_bot.models import RedditPost


TOKEN_URL = "https://www.reddit.com/api/v1/access_token"
API_BASE = "https://oauth.reddit.com"


class RedditAPI:
    def __init__(self, config: AppConfig) -> None:
        self.config = config
        self._access_token = ""
        self._expires_at = 0.0

    def fetch_hot_posts(self, subreddit: str, limit: int) -> list[RedditPost]:
        payload = self._request_json(f"{API_BASE}/r/{subreddit}/hot?limit={limit}")
        children = payload.get("data", {}).get("children", [])
        posts: list[RedditPost] = []
        for child in children:
            data = child.get("data", {})
            posts.append(
                RedditPost(
                    subreddit=subreddit,
                    post_id=str(data.get("id", "")),
                    title=str(data.get("title", "")),
                    author=str(data.get("author", "")),
                    permalink=f"https://www.reddit.com{data.get('permalink', '')}",
                    url=str(data.get("url", "")),
                    selftext=str(data.get("selftext", "")),
                    score=int(data.get("score", 0)),
                    comments=int(data.get("num_comments", 0)),
                    upvote_ratio=float(data.get("upvote_ratio", 0.0) or 0.0),
                    created_utc=float(data.get("created_utc", 0.0) or 0.0),
                    over_18=bool(data.get("over_18", False)),
                    stickied=bool(data.get("stickied", False)),
                )
            )
        return posts

    def _request_json(self, url: str) -> dict[str, Any]:
        token = self._get_access_token()
        request = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": self.config.reddit_user_agent,
                "Accept": "application/json",
            },
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))

    def _get_access_token(self) -> str:
        now = time.time()
        if self._access_token and now < self._expires_at - 60:
            return self._access_token

        body = self._build_token_request_body()
        basic = base64.b64encode(
            f"{self.config.reddit_client_id}:{self.config.reddit_client_secret}".encode("utf-8")
        ).decode("ascii")
        request = urllib.request.Request(
            TOKEN_URL,
            data=body.encode("utf-8"),
            headers={
                "Authorization": f"Basic {basic}",
                "User-Agent": self.config.reddit_user_agent,
                "Content-Type": "application/x-www-form-urlencoded",
            },
            method="POST",
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = json.loads(response.read().decode("utf-8"))

        self._access_token = str(payload["access_token"])
        expires_in = int(payload.get("expires_in", 3600))
        self._expires_at = now + expires_in
        return self._access_token

    def _build_token_request_body(self) -> str:
        if self.config.reddit_username and self.config.reddit_password:
            return urllib.parse.urlencode(
                {
                    "grant_type": "password",
                    "username": self.config.reddit_username,
                    "password": self.config.reddit_password,
                    "scope": "read",
                }
            )
        return urllib.parse.urlencode({"grant_type": "client_credentials"})
