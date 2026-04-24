from __future__ import annotations

import json
import urllib.request
from pathlib import Path

from reddit_hot_alert_bot.analysis import AnalysisResult


def write_slack_preview(run_dir: Path, analysis: AnalysisResult) -> Path:
    preview_path = run_dir / "slack-preview.json"
    preview_path.write_text(json.dumps(build_slack_payload(analysis), ensure_ascii=False, indent=2))
    return preview_path


def build_slack_payload(analysis: AnalysisResult) -> dict:
    top_lines = []
    for post in analysis.top_posts[:5]:
        top_lines.append(
            f"• r/{post.subreddit}: {post.title} (score={post.score}, comments={post.comments})"
        )

    spike_lines = []
    for spike in analysis.keyword_spikes[:5]:
        spike_lines.append(
            f"• {spike.keyword}: {spike.current_count} mentions, {spike.spike_factor}x baseline"
        )

    return {
        "text": "Reddit Hot Alert Report",
        "blocks": [
            {
                "type": "section",
                "text": {"type": "mrkdwn", "text": "*Reddit Hot Alert Report*"},
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "\n".join(top_lines) if top_lines else "No hot posts crossed the threshold today.",
                },
            },
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": "\n".join(spike_lines) if spike_lines else "No keyword spikes detected.",
                },
            },
        ],
    }


def send_slack_alert(webhook_url: str, analysis: AnalysisResult, run_dir: Path) -> Path | None:
    if not webhook_url:
        return None
    payload = build_slack_payload(analysis)
    request = urllib.request.Request(
        webhook_url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        response_body = response.read().decode("utf-8", errors="replace")

    result_path = run_dir / "slack-result.json"
    result_path.write_text(
        json.dumps({"status": response.status, "body": response_body}, ensure_ascii=False, indent=2)
    )
    return result_path
