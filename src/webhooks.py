"""
webhooks.py
===========
A WEBHOOK = "call this URL whenever something important happens".
Example: you register your own URL for the "resume_parsed" event, and every
time someone uploads a resume, your URL automatically gets a POST request
with the details -- no need to keep polling our API for updates.

This is an in-memory implementation (webhooks reset when the app restarts).
For a real production system you'd store registered webhook URLs in the
database instead of a Python dictionary -- everything else would stay the same.

We use Python's built-in `urllib` instead of the third-party `requests`
library so this file works with ZERO extra installs.
"""

import json
import urllib.request
import urllib.error
from datetime import datetime
from typing import Dict, List

from src.logger import logger

# The list of event types our system supports
SUPPORTED_EVENTS = {"resume_parsed", "resume_deleted", "match_found"}


class WebhookService:
    def __init__(self):
        # { "resume_parsed": [ {"url": "...", "headers": {...}}, ... ], ... }
        self.webhooks: Dict[str, List[Dict]] = {event: [] for event in SUPPORTED_EVENTS}

    def register(self, event: str, url: str, headers: Dict = None) -> bool:
        """Add a URL that should be called whenever `event` happens."""
        if event not in self.webhooks:
            return False
        self.webhooks[event].append({"url": url, "headers": headers or {}})
        logger.info(f"Webhook registered for '{event}' -> {url}")
        return True

    def unregister(self, event: str, url: str) -> bool:
        """Remove a previously registered webhook URL."""
        if event not in self.webhooks:
            return False
        before = len(self.webhooks[event])
        self.webhooks[event] = [w for w in self.webhooks[event] if w["url"] != url]
        return len(self.webhooks[event]) < before

    def trigger(self, event: str, data: Dict) -> int:
        """
        Sends `data` (as JSON) to every URL registered for `event`.
        Returns how many webhooks were attempted to send.
        Failures are logged but never crash the main app (a slow/broken
        webhook URL should not block resume parsing).
        """
        if event not in self.webhooks:
            return 0

        payload = json.dumps({
            "event": event,
            "data": data,
            "timestamp": datetime.now().isoformat(),
        }).encode("utf-8")

        sent = 0
        for hook in self.webhooks[event]:
            try:
                req = urllib.request.Request(
                    hook["url"],
                    data=payload,
                    headers={"Content-Type": "application/json", **hook["headers"]},
                    method="POST",
                )
                # short timeout so one slow webhook can't hang the whole app
                urllib.request.urlopen(req, timeout=5)
                sent += 1
            except urllib.error.URLError as e:
                logger.warning(f"Webhook to {hook['url']} failed: {e}")

        return sent


# A single shared instance used across the whole app
webhook_service = WebhookService()
