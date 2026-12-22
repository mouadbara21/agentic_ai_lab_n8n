"""Offline tests of the database rules. No Ollama or n8n needed: python -m pytest"""
import asyncio
import sqlite3

import pytest

import store


def fake_embed(text):
    """One dimension per topic word: enough to check which turn is the closest."""
    return [text.lower().count(w) + 0.01 for w in ("order", "return", "damage", "shipping")]


@pytest.fixture(autouse=True)
def db(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(store, "embed", fake_embed)
    store.init_db()


def rows(sql, *args):
    con = sqlite3.connect(store.DB_PATH)
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def test_reopening_keeps_exactly_two_orders():
    store.init_db()
    assert rows("SELECT COUNT(*) FROM orders") == [(2,)]


def test_only_the_owner_sees_an_order():
    assert store.order_status("A", "A101") == "Shipped, ETA two days"
    assert store.order_status("B", "A101") == "Unavailable"
    assert store.order_status("B", "b202") == "Processing"
    assert store.order_status("B", "Z999") == store.order_status("B", "A101")


def test_turn_is_saved_once_per_customer_and_event():
    assert store.save_turn("A", "e1", "q", "first") == "stored"
    assert store.save_turn("A", "e1", "q", "second") == "duplicate"
    assert store.save_turn("B", "e1", "q", "other") == "stored"
    assert rows("SELECT reply FROM turns WHERE customer='A'") == [("first",)]


def test_recall_is_isolated_and_handles_no_history():
    store.save_turn("A", "e1", "Where is order A101?", "Shipped")
    assert store.recall_turns("B", "Where is order A101?") == []


def test_recall_returns_closest_and_latest_without_duplicates():
    store.save_turn("A", "e1", "Where is my order?", "Shipped")
    assert len(store.recall_turns("A", "order")) == 1
    store.save_turn("A", "e2", "Can I return it?", "30 days")
    store.save_turn("A", "e3", "How long is shipping?", "3-5 days")
    turns = store.recall_turns("A", "order")
    assert [(t["why"], t["question"]) for t in turns] == [
        ("closest", "Where is my order?"), ("latest", "How long is shipping?")]


def test_case_is_unique_per_event_and_keeps_first_details():
    ref = store.open_case("A", "e1", "high", "Wants a refund")
    assert store.open_case("A", "e1", "low", "changed") == ref
    assert store.open_case("A", "e2") != ref
    assert store.count_cases("A", "e1") == 1
    assert rows("SELECT frustration, summary FROM cases WHERE event='e1'") == [("high", "Wants a refund")]


def test_unknown_customer_is_rejected():
    with pytest.raises(ValueError):
        store.open_case("C", "e1")


def test_server_exposes_the_five_tools_and_policy_handles_unknown_topics():
    import server

    names = {t.name for t in asyncio.run(server.mcp.list_tools())}
    assert names == {"get_order_status", "policy", "recall", "remember", "request_review"}
    assert "30 days" in server.policy("Returns")
    assert "Unknown topic" in server.policy("payment")
