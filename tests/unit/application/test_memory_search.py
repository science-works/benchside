import json
from pathlib import Path

import pytest

from benchside.application.app import App
from benchside.config import Paths
from benchside.domain.shared.error import BenchsideError
from tests.unit.application.test_native import Notebook


def test_old_results_are_scoped_current_and_exact_without_a_new_session(tmp_path):
    root = tmp_path / "store"
    app = App(Paths(home=root, store_root=root, repo_root=tmp_path))

    def setup(key):
        c = app.run({"action": "setup", "project_key": key})
        return {k: c[k] for k in ("project_id", "session_id")}

    a, b = setup("A"), setup("B")
    old = app.run({**a, "action": "notebook.decide", "decision": "Use CAFÉ protocol."})["recorded"]
    new = app.run(
        {**a, "action": "notebook.decide", "decision": "Use second protocol.", "supersedes": old}
    )["recorded"]
    q = app.run({**a, "action": "notebook.question", "question": "Which protocol?"})
    app.run({**a, "action": "notebook.answer", "question_id": q["recorded"], "answer": "Café"})
    app.run(
        {
            **a,
            "action": "notebook.record",
            "record": {
                "kind": "evidence",
                "summary": "Check",
                "details": ["Notes"],
                "sources": ["café.csv"],
            },
        }
    )
    app.run({**b, "action": "notebook.decide", "decision": "Café confidential B"})
    for i in range(7):
        app.run({**a, "action": "notebook.decide", "decision": f"Later {i}"})

    def files():
        return {p: p.read_bytes() for p in Path(root).rglob("*") if p.is_file()}

    before = files()
    request = {"action": "search", "project_id": a["project_id"], "query": "cafe\u0301"}
    result = app.run(request)
    assert "confidential" not in json.dumps(result)
    assert result["total"] == 3
    hits = {h["kind"]: h for h in result["matches"]}
    assert hits["decision"]["item"]["decision"] == "Use CAFÉ protocol."
    assert hits["decision"]["superseded_by"] == [new]
    assert hits["question"]["item"]["answer"] == "Café"
    assert hits["record"]["item"]["sources"] == ["café.csv"]
    assert app.run({**request, "kind": "decision"})["matches"] == [hits["decision"]]
    assert app.run({**request, "limit": 1, "offset": 1})["matches"] == result["matches"][1:2]
    for bad in (
        {"query": " "},
        {"limit": True},
        {"limit": 10000},
        {"kind": "unknown"},
        {"project_id": "consent-ledger"},
        {"offset": -1},
    ):
        with pytest.raises(BenchsideError):
            app.run({**request, **bad})
    assert files() == before


def test_native_search_is_private_and_does_not_return_unrelated_recent_entries():
    book = Notebook()
    a = book.setup()
    book.run({"action": "notebook.decide", **a, "decision": "Compare old baselines"})
    book.run({"action": "notebook.decide", **a, "decision": "Unrelated recent work"})
    before = book.document
    result = book.run({"action": "search", "project_id": a["project_id"], "query": "baselines"})
    assert result["ok"] and result["result"]["total"] == 1
    assert not result["changed"] and not result["project_journal"]
    assert book.document == before


def test_search_matches_words_across_accents_and_dash_styles_and_ids_only_in_full():
    book = Notebook()
    ctx = book.setup()

    def lookup(query):
        return book.run({"action": "search", "project_id": ctx["project_id"], "query": query})[
            "result"
        ]["matches"]

    old = book.run({"action": "notebook.decide", **ctx, "decision": "Use Café—Press"})[
        "result"
    ]["recorded"]
    new = book.run({
        "action": "notebook.decide", **ctx, "decision": "Use filter", "supersedes": old,
    })["result"]["recorded"]
    book.run({
        "action": "notebook.gap", **ctx, "basis": "researcher_reported",
        "gap": {"kind": "workflow_problem", "description": "Long queues", "labels": ["other"]},
    })
    book.run({"action": "notebook.question", **ctx, "question": "Which time?"})
    assert [row["id"] for row in lookup(old)] == [old]
    assert lookup(new)[0]["item"]["supersedes"] == old
    assert not lookup(old[2:10])
    assert not lookup(lookup("time")[0]["id"][2:10])
    assert not lookup("researcher") and not lookup("workflow_problem") and not lookup("other")
    assert lookup("queues")[0]["kind"] == "gap"
    assert lookup("cafe-press")[0]["item"]["decision"] == "Use Café—Press"
    assert lookup("CAFÉ‑PRESS")[0]["superseded_by"] == [new]
    assert not book.run({"action": "search", "project_id": ctx["project_id"], "query": "\u0301"})["ok"]
