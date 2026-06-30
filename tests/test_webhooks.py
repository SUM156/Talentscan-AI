"""Tests for webhooks.py — registration logic doesn't require any network calls."""
from src.webhooks import WebhookService


def test_register_unknown_event_fails():
    service = WebhookService()
    assert service.register("not_a_real_event", "https://example.com") is False


def test_register_and_unregister():
    service = WebhookService()
    assert service.register("resume_parsed", "https://example.com/hook") is True
    assert len(service.webhooks["resume_parsed"]) == 1

    assert service.unregister("resume_parsed", "https://example.com/hook") is True
    assert len(service.webhooks["resume_parsed"]) == 0


def test_trigger_with_no_webhooks_registered():
    service = WebhookService()
    # No webhooks registered for this event -> should return 0, not crash
    sent = service.trigger("resume_parsed", {"id": 1})
    assert sent == 0
