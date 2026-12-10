"""Tests for app_model/ai.py: the AI helper. No internet and no API key are needed."""
import re
from pathlib import Path

import pandas as pd
import pytest
from openai import OpenAIError

from app_model import ai
from app_model.ai import AI_PROVIDER, AI_SETTINGS, SYSTEM_PROMPT, ask_ai, build_data_summary, make_client
from conftest import FakeClient

ROOT = Path(__file__).parent.parent


@pytest.fixture
def health():
    """25 countries, so 'country' counts as a label column (more than 20 different values)."""
    return pd.DataFrame({
        "row_id": range(1, 26),
        "country": [f"Country {i}" for i in range(25)],
        "continent": ["Europe"] * 15 + ["Asia"] * 10,
        "cases": range(100, 125),
        "deaths": [0] * 5 + list(range(1, 21)),
    })


# ---- build_data_summary: what the AI is told about the data ---------------------------

def test_summary_mentions_rows_and_columns(health):
    text = build_data_summary(health)
    assert "25 rows" in text and "continent" in text


def test_summary_counts_the_categories(health):
    text = build_data_summary(health)
    assert "Europe: 15" in text and "Asia: 10" in text


def test_summary_leaves_row_id_out_of_the_statistics(health):
    statistics = build_data_summary(health).split("Numeric columns")[1].split("Rows per")[0]
    assert "row_id" not in statistics


def test_summary_names_the_top_rows(health):
    assert "Top 3 by cases: Country 24: 124, Country 23: 123, Country 22: 122" in build_data_summary(health)


def test_summary_warns_about_zeros(health):
    text = build_data_summary(health)
    assert "deaths: 5" in text and "not reported" in text


def test_summary_without_a_text_column_has_no_top_lines():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "Top" not in text


# ---- ask_ai: the conversation with the service (a fake stands in for it) --------------

def test_ask_ai_sends_instructions_then_summary_then_history_then_question(health):
    client = FakeClient()
    history = [{"role": "user", "content": "earlier"}, {"role": "assistant", "content": "reply"}]
    answer = ask_ai("And now?", health, client=client, history=history)
    assert answer == "fake answer"
    assert [m["role"] for m in client.sent] == ["system", "system", "user", "assistant", "user"]
    assert client.sent[0]["content"] == SYSTEM_PROMPT
    assert "25 rows" in client.sent[1]["content"]
    assert client.sent[-1] == {"role": "user", "content": "And now?"}


def test_ask_ai_uses_the_configured_model_and_a_low_temperature(health):
    client = FakeClient()
    ask_ai("hi", health, client=client)
    assert client.options["model"] == AI_SETTINGS[AI_PROVIDER]["model"]
    assert client.options["temperature"] == 0.2


def test_ask_ai_without_a_key_does_not_crash(health):
    assert "No API key" in ask_ai("hi", health)


def test_ask_ai_turns_a_service_error_into_a_message(health):
    answer = ask_ai("hi", health, client=FakeClient(error=OpenAIError("boom")))
    assert answer.startswith("The AI service returned an error") and "boom" in answer


def test_ask_ai_hints_when_the_model_was_retired(health):
    error = OpenAIError("model not found")
    error.status_code = 404
    assert "retired" in ask_ai("hi", health, client=FakeClient(error=error))


@pytest.mark.parametrize("provider, web_address", [("groq", "groq.com"), ("openai", "openai.com")])
def test_make_client_points_at_the_chosen_provider(monkeypatch, provider, web_address):
    monkeypatch.setattr(ai, "AI_PROVIDER", provider)
    assert web_address in str(make_client("not-a-real-key").base_url)


# ---- secrets: no key may ever be written in the code --------------------------------

def test_no_api_key_is_written_in_the_source_code():
    pattern = re.compile(r"(gsk_|sk-)[A-Za-z0-9_-]{20,}")
    for name in ("app_model/ai.py", "pages/4_Ask_AI.py", ".streamlit/secrets.toml.example"):
        assert not pattern.search((ROOT / name).read_text()), f"a key looks to be written in {name}"


def test_the_secrets_example_holds_only_a_placeholder():
    text = (ROOT / ".streamlit" / "secrets.toml.example").read_text()
    assert 'AI_API_KEY = "paste-your-key-here"' in text
