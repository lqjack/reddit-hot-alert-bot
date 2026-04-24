from __future__ import annotations

import json
from pathlib import Path

from reddit_hot_alert_bot.alerts import send_slack_alert, write_slack_preview
from reddit_hot_alert_bot.analysis import analyze_posts
from reddit_hot_alert_bot.collector import collect_posts
from reddit_hot_alert_bot.config import load_config
from reddit_hot_alert_bot.reddit_api import RedditAPI
from reddit_hot_alert_bot.reporting import make_run_dir, write_outputs


def main() -> int:
    config = load_config()
    config.output_root.mkdir(parents=True, exist_ok=True)
    config.state_root.mkdir(parents=True, exist_ok=True)

    run_dir = make_run_dir(config.output_root)
    history_path = config.state_root / "keyword_history.json"

    api = RedditAPI(config)
    posts = collect_posts(api, config)
    analysis, next_history = analyze_posts(posts, config, history_path)

    write_outputs(run_dir, config, analysis)
    write_slack_preview(run_dir, analysis)
    history_path.write_text(json.dumps(next_history, ensure_ascii=False, indent=2))

    if config.alert_slack_webhook_url:
        send_slack_alert(config.alert_slack_webhook_url, analysis, run_dir)

    print(f"run_dir={run_dir}")
    print(f"posts={len(posts)}")
    print(f"top_posts={len(analysis.top_posts)}")
    print(f"keyword_spikes={len(analysis.keyword_spikes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
