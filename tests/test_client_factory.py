"""
Tests for the centralized Anthropic client factory and safe call wrapper.
"""

from httpx import Response

from agents.client_factory import (
    DEFAULT_MAX_RETRIES,
    DEFAULT_TIMEOUT,
    build_client,
    safe_create,
)
from agents.web_researcher import WebResearcherAgent
from tests.conftest import ANTHROPIC_MESSAGES_URL

MESSAGE_KWARGS = {
    "model": "claude-sonnet-4-5-20250929",
    "max_tokens": 100,
    "system": "system prompt",
    "messages": [{"role": "user", "content": "hello"}],
}


class TestBuildClient:
    def test_defaults(self, monkeypatch):
        monkeypatch.delenv("REQUEST_TIMEOUT", raising=False)
        monkeypatch.delenv("RETRY_ATTEMPTS", raising=False)
        client = build_client(api_key="test_key")
        assert client.timeout == DEFAULT_TIMEOUT
        assert client.max_retries == DEFAULT_MAX_RETRIES

    def test_reads_env_config(self, monkeypatch):
        monkeypatch.setenv("REQUEST_TIMEOUT", "42")
        monkeypatch.setenv("RETRY_ATTEMPTS", "7")
        client = build_client(api_key="test_key")
        assert client.timeout == 42
        assert client.max_retries == 7

    def test_invalid_env_falls_back_to_defaults(self, monkeypatch):
        monkeypatch.setenv("REQUEST_TIMEOUT", "not-an-int")
        monkeypatch.setenv("RETRY_ATTEMPTS", "")
        client = build_client(api_key="test_key")
        assert client.timeout == DEFAULT_TIMEOUT
        assert client.max_retries == DEFAULT_MAX_RETRIES


class TestSafeCreate:
    def test_success_returns_text(self, mock_anthropic_api):
        client = build_client(api_key="test_key")
        outcome = safe_create(client, **MESSAGE_KWARGS)
        assert outcome["status"] == "completed"
        assert "mocked response" in outcome["text"]

    def test_server_error_returns_error_dict(self, mock_anthropic_api):
        # Disable client-side retries so the 500 surfaces immediately.
        client = build_client(api_key="test_key")
        client.max_retries = 0
        mock_anthropic_api.post(ANTHROPIC_MESSAGES_URL).mock(
            return_value=Response(500, json={"error": "server boom"})
        )
        outcome = safe_create(client, **MESSAGE_KWARGS)
        assert outcome["status"] == "error"
        assert "error" in outcome


class TestAgentErrorHandling:
    def test_web_researcher_surfaces_error_dict(self, mock_anthropic_api):
        agent = WebResearcherAgent(api_key="test_key")
        agent.client.max_retries = 0
        mock_anthropic_api.post(ANTHROPIC_MESSAGES_URL).mock(
            return_value=Response(500, json={"error": "server boom"})
        )
        result = agent.research("test query")
        assert result["status"] == "error"
        assert result["agent"] == "web_researcher"
        assert "error" in result

    def test_web_researcher_success_returns_result(self, mock_anthropic_api):
        agent = WebResearcherAgent(api_key="test_key")
        result = agent.research("test query")
        assert result["status"] == "completed"
        assert "mocked response" in result["result"]
