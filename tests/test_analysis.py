from pathlib import Path

from reddit_hot_alert_bot.analysis import analyze_posts, score_post, tokenize
from reddit_hot_alert_bot.config import AppConfig
from reddit_hot_alert_bot.models import RedditPost


def make_config(tmp_path: Path) -> AppConfig:
    return AppConfig(
        reddit_client_id="id",
        reddit_client_secret="secret",
        reddit_user_agent="test-agent",
        reddit_username="",
        reddit_password="",
        monitored_subreddits=["technology"],
        monitored_keywords=["ai", "python"],
        post_limit=10,
        hot_post_min_score=100,
        hot_post_min_comments=10,
        keyword_spike_min_count=1,
        keyword_spike_factor=1.5,
        alert_slack_webhook_url="",
        output_root=tmp_path / "runs",
        state_root=tmp_path / "state",
    )


def make_post(title: str, score: int = 100, comments: int = 20) -> RedditPost:
    return RedditPost(
        subreddit="technology",
        post_id=title.lower().replace(" ", "-"),
        title=title,
        author="tester",
        permalink="https://www.reddit.com/r/technology/comments/test",
        url="https://example.com",
        selftext="",
        score=score,
        comments=comments,
        upvote_ratio=0.95,
        created_utc=1_700_000_000.0,
        over_18=False,
        stickied=False,
    )


def test_tokenize_normalizes_case() -> None:
    assert tokenize("OpenAI launches Python SDK!") == ["openai", "launches", "python", "sdk"]


def test_score_post_rewards_keyword_hits() -> None:
    post = make_post("AI Python launch")
    score = score_post(post, ["ai", "python"])
    assert score > 0
    assert post.keyword_hits == ["ai", "python"]


def test_analyze_posts_detects_keyword_spikes(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    history_path = tmp_path / "history.json"
    history_path.write_text('{"ai": [1, 1], "python": [1, 1]}')
    posts = [make_post("AI Python launch"), make_post("AI market update", score=120, comments=11)]

    analysis, next_history = analyze_posts(posts, config, history_path)

    assert analysis.top_posts
    assert any(spike.keyword == "ai" for spike in analysis.keyword_spikes)
    assert "ai" in next_history
