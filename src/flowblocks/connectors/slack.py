"""Slack chat.postMessage adapter."""

import os
import requests


def post_message(channel: str, text: str, token: str | None = None) -> dict:
    token = token or os.getenv("SLACK_BOT_TOKEN", "")
    if not token or not channel:
        raise ValueError("Set SLACK_BOT_TOKEN and Slack channel ID")
    response = requests.post(
        "https://slack.com/api/chat.postMessage",
        headers={"Authorization": f"Bearer {token}"},
        json={"channel": channel, "text": text},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()
    if not data.get("ok"):
        raise RuntimeError(f"Slack API error: {data.get('error')}")
    return data
