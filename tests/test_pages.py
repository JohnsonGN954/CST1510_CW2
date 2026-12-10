"""Page protection, tested with Streamlit's AppTest (runs a page without a browser)."""
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from conftest import FakeClient

ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize("page", ["1_Data.py", "2_Dashboard.py", "3_Manage.py", "4_Ask_AI.py"])
def test_logged_out_visitor_sees_only_a_warning(page):
    at = AppTest.from_file(str(ROOT / "pages" / page), default_timeout=30).run()
    assert not at.exception
    assert len(at.warning) == 1                       # "Please log in first"
    assert len(at.dataframe) == 0 and len(at.metric) == 0   # nothing from the database was shown


def test_dashboard_shows_the_health_summary_when_logged_in(tmp_path, monkeypatch):
    from app_model import db
    monkeypatch.setattr(db.connect_database, "__defaults__", (tmp_path / "test.db",))   # never touch the real database
    at = AppTest.from_file(str(ROOT / "pages" / "2_Dashboard.py"), default_timeout=60)
    at.session_state["logged_in"] = True
    at.session_state["username"] = "tester"
    at.session_state["role"] = "user"
    at.run()
    assert not at.exception
    assert [m.label for m in at.metric[:4]] == ["Countries", "Cases", "Deaths", "Fatality rate"]


def logged_in_page(page, tmp_path, monkeypatch):
    """Open a page as a logged-in user, with a temporary database."""
    from app_model import db
    monkeypatch.setattr(db.connect_database, "__defaults__", (tmp_path / "test.db",))   # never touch the real database
    at = AppTest.from_file(str(ROOT / "pages" / page), default_timeout=60)
    at.session_state["logged_in"] = True
    at.session_state["username"] = "tester"
    at.session_state["role"] = "user"
    return at


def test_ask_ai_page_shows_the_key_instructions_when_there_is_no_key(tmp_path, monkeypatch):
    monkeypatch.delenv("AI_API_KEY", raising=False)
    monkeypatch.setattr(st, "secrets", {})                 # pretend there is no secrets file
    at = logged_in_page("4_Ask_AI.py", tmp_path, monkeypatch).run()
    assert not at.exception
    assert "needs an API key" in at.info[0].value
    assert len(at.chat_input) == 0                          # no chat box without a key


def test_ask_ai_page_answers_a_question_using_a_fake_client(tmp_path, monkeypatch):
    from app_model import ai
    monkeypatch.setenv("AI_API_KEY", "not-a-real-key")
    client = FakeClient()
    monkeypatch.setattr(ai, "make_client", lambda key: client)
    at = logged_in_page("4_Ask_AI.py", tmp_path, monkeypatch).run()
    at.chat_input[0].set_value("Which continent has the most countries?").run()
    assert not at.exception
    assert [m.name for m in at.chat_message] == ["user", "assistant"]
    assert at.chat_message[1].markdown[0].value == "fake answer"
    assert client.sent[-1]["content"] == "Which continent has the most countries?"
    assert "Africa: 58" in client.sent[1]["content"]        # the real data summary reached the AI
