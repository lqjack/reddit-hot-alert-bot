from __future__ import annotations

import dataclasses
import json
from datetime import datetime, timezone
from pathlib import Path

from reddit_hot_alert_bot.analysis import AnalysisResult
from reddit_hot_alert_bot.config import AppConfig


def make_run_dir(output_root: Path) -> Path:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%SZ")
    run_dir = output_root / timestamp
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir


def write_outputs(run_dir: Path, config: AppConfig, analysis: AnalysisResult) -> None:
    posts_path = run_dir / "posts.json"
    report_json_path = run_dir / "report.json"
    report_md_path = run_dir / "report.md"
    metadata_path = run_dir / "metadata.json"

    posts_path.write_text(
        json.dumps([dataclasses.asdict(post) for post in analysis.posts], ensure_ascii=False, indent=2)
    )
    report_json_path.write_text(
        json.dumps(
            {
                "summary_lines": analysis.summary_lines,
                "keyword_counts": analysis.keyword_counts,
                "keyword_spikes": [dataclasses.asdict(item) for item in analysis.keyword_spikes],
                "top_posts": [dataclasses.asdict(post) for post in analysis.top_posts],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    report_md_path.write_text(render_markdown_report(config, analysis))
    metadata_path.write_text(
        json.dumps(
            {
                "subreddits": config.monitored_subreddits,
                "keywords": config.monitored_keywords,
                "post_limit": config.post_limit,
                "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


def render_markdown_report(config: AppConfig, analysis: AnalysisResult) -> str:
    lines = [
        "# Reddit Hot Alert Report",
        "",
        "## Summary",
        "",
    ]
    lines.extend(f"- {line}" for line in analysis.summary_lines)
    lines.extend(
        [
            "",
            "## Keyword Spikes",
            "",
        ]
    )
    if analysis.keyword_spikes:
        for spike in analysis.keyword_spikes:
            lines.append(
                f"- `{spike.keyword}` current=`{spike.current_count}` avg=`{spike.historical_average}` factor=`{spike.spike_factor}`"
            )
    else:
        lines.append("- No keyword spikes detected.")

    lines.extend(
        [
            "",
            "## Top Posts",
            "",
        ]
    )
    for post in analysis.top_posts:
        lines.extend(
            [
                f"### r/{post.subreddit} - {post.title}",
                "",
                f"- Author: u/{post.author}",
                f"- Score: {post.score}",
                f"- Comments: {post.comments}",
                f"- Upvote ratio: {post.upvote_ratio}",
                f"- Momentum score: {post.momentum_score}",
                f"- Keyword hits: {', '.join(post.keyword_hits) if post.keyword_hits else '-'}",
                f"- Link: {post.permalink}",
                "",
            ]
        )
    if not analysis.top_posts:
        lines.append("- No posts crossed the configured alert thresholds.")

    lines.extend(
        [
            "",
            "## Tracked Subreddits",
            "",
            f"- {', '.join(config.monitored_subreddits)}",
            "",
            "## Tracked Keywords",
            "",
            f"- {', '.join(config.monitored_keywords)}",
            "",
        ]
    )
    return "\n".join(lines)
