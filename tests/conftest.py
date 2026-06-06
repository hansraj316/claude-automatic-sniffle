"""
Pytest configuration and fixtures
"""

import json
import os
import sys
from pathlib import Path

import pytest
import respx
from httpx import Response

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# The Anthropic Messages API endpoint that the SDK posts to.
ANTHROPIC_MESSAGES_URL = "https://api.anthropic.com/v1/messages"

# Canned JSON body returned by the mocked agents so the suite runs offline.
MOCK_MESSAGE_TEXT = json.dumps({"summary": "mocked response", "confidence": "high"})


def make_messages_response(text: str = MOCK_MESSAGE_TEXT) -> dict:
    """Build a minimal valid Anthropic Messages API JSON body."""
    return {
        "id": "msg_test_0001",
        "type": "message",
        "role": "assistant",
        "model": "claude-sonnet-4-5-20250929",
        "content": [{"type": "text", "text": text}],
        "stop_reason": "end_turn",
        "stop_sequence": None,
        "usage": {"input_tokens": 10, "output_tokens": 20},
    }


@pytest.fixture(autouse=True)
def mock_anthropic_api():
    """
    Intercept all Anthropic Messages API calls at the httpx transport layer so
    tests are deterministic, free, and require no real API key or network.
    """
    with respx.mock(assert_all_called=False) as mock:
        mock.post(ANTHROPIC_MESSAGES_URL).mock(
            return_value=Response(200, json=make_messages_response())
        )
        yield mock


@pytest.fixture(scope="session")
def test_api_key():
    """API key for testing"""
    return os.getenv("ANTHROPIC_API_KEY", "test_api_key")


@pytest.fixture(scope="session")
def test_data_dir():
    """Test data directory"""
    test_dir = Path(__file__).parent / "test_data"
    test_dir.mkdir(exist_ok=True)
    return test_dir


@pytest.fixture
def sample_document():
    """Sample document for testing"""
    return """
    Artificial Intelligence (AI) refers to the simulation of human intelligence
    in machines that are programmed to think and learn. AI agents are autonomous
    entities that perceive their environment and take actions to achieve goals.
    """


@pytest.fixture
def sample_research_data():
    """Sample research data"""
    return {
        "query": "AI developments 2025",
        "sources": [
            {
                "url": "https://example.com/ai-2025",
                "title": "AI Trends 2025",
                "content": "AI is advancing rapidly...",
            }
        ],
        "findings": ["Multi-agent systems are growing", "LLMs are becoming more capable"],
    }
