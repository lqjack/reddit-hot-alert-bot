# Reddit App Registration Draft

Repository URL:

```text
https://github.com/lqjack/reddit-hot-alert-bot
```

## What benefit/purpose will the bot/app have for Redditors?

This application helps Redditors discover trending topics and community discussions more efficiently by aggregating daily hot posts from selected subreddits, tracking keyword spikes, and producing source-linked summaries and alerts. It reduces manual tab switching while keeping the original Reddit posts and communities as the primary source of truth.

## Provide a detailed description of what the Bot/App will be doing on the Reddit platform.

The app uses the official Reddit OAuth API to read hot post listings from configured public subreddits. It analyzes title and self-text keywords, ranks posts by momentum, compares daily keyword frequencies against a rolling baseline, and generates daily markdown/JSON reports plus optional Slack alerts. The app is read-only: it does not vote, comment, DM, moderate, or auto-post content.

## What is missing from Devvit that prevents building on that platform?

This project needs an external scheduled monitoring pipeline, custom cross-subreddit aggregation, rolling historical baselines, and integrations with off-platform alert channels such as Slack. Devvit is focused on in-Reddit experiences and does not fit this external analytics plus alerting workflow.

## Provide a link to source code or platform that will access the API.

```text
https://github.com/lqjack/reddit-hot-alert-bot
```

## What subreddits do you intend to use the bot/app in?

Read-only monitoring only:

- `all`
- `askreddit`
- `technology`
- `news`
- `worldnews`
- `science`
- `programming`

The app does not post into these subreddits. It only reads public hot listings through the official API.
