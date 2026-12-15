"""Each host call is stateless. The only durable inputs are verified host readbacks."""

import copy
import json

import pytest

from benchside.application.native import markdown, pack, reference, run_native, unpack
from benchside.domain.shared.error import BenchsideError
from tests.unit.application.test_native import Notebook


def call(book, action, **kw):
    return run_native(
        {
            "action": "native." + action,
            "document": book.document,
            "workspace_id": book.workspace_id,
            **kw,
        }
    )


def save(book, command, archives=None, **kw):
    response = call(book, "run", request=command, archive_files=archives or {}, **kw)
    assert response["ok"], response.get("error")
    book.document = response["markdown"]
    assert book.confirm(response)["saved"]
    return response["result"]


def prepare(book, project, archives):
    base = reference(unpack(book.document)[0])
    backup = call(book, "backup", archive_files=archives)
    plan = call(book, "archive", project_id=project, expected=base)
    assert "markdown" not in plan and not plan["saved"]
    return dict(
        project_id=project,
        expected=base,
        backup=backup["backup"],
        readback=plan["archive_file"],
        locator="file-" + plan["sha256"],
    )


def rotate(book, project, archives):
    args = prepare(book, project, archives)
    response = call(book, "archive", **args)
    assert response["changed"] and not response["saved"]
    assert response["snapshot"]["schema"] == "benchside.native.v7"
    book.document = response["markdown"]
    assert book.confirm(response)["saved"]
    archives[args["locator"]] = args["readback"]


def test_archives_preserve_project_scope_sessions_and_corrections():
    b = Notebook()
    a, other = b.setup(), b.setup("other")
    save(b, {"action": "notebook.decide", **other, "decision": "Secret B"})
    first = save(b, {"action": "notebook.decide", **a, "decision": "Old A"})["recorded"]
    question = save(b, {"action": "notebook.question", **a, "question": "Why A?"})["recorded"]
    files = {}
    rotate(b, a["project_id"], files)
    only_a = dict(files)
    rotate(b, other["project_id"], files)
    assert len(call(b, "inspect")["archives"]) == 2
    save(b, {"action": "notebook.decide", **other, "decision": "B recent"}, files)
    save(
        b,
        {"action": "notebook.answer", **a, "question_id": question, "answer": "Because A"},
        only_a,
    )
    new = save(
        b, {"action": "notebook.decide", **a, "decision": "New A", "supersedes": first}, only_a
    )["recorded"]
    rotate(b, a["project_id"], files)
    before = b.document
    found = save(b, {"action": "search", "project_id": a["project_id"], "query": "old"}, files)
    assert found["matches"][0]["superseded_by"] == [new]
    recalled = save(b, {"action": "recall", "history": "all", **a}, files)
    assert recalled["recent_questions"][0]["answer"] == "Because A"
    assert [d["decision"] for d in recalled["recent_decisions"]] == ["Old A", "New A"]
    assert "Secret B" not in json.dumps(recalled)
    second = save(b, {"action": "recall", **other}, files)
    assert [d["decision"] for d in second["recent_decisions"]] == ["Secret B", "B recent"]
    assert b.document == before


def test_archive_requires_verified_backup_readback_and_current_base():
    b = Notebook()
    a = b.setup()
    save(b, {"action": "notebook.decide", **a, "decision": "Original"})
    args = prepare(b, a["project_id"], {})
    before = b.document
    for bad in (
        {"backup": None},
        {"readback": args["readback"] + "!"},
        {"locator": "page-a"},
        {"locator": "../other"},
        {"locator": "memory/state.md"},
        {"locator": "https://example.invalid/project"},
    ):
        with pytest.raises(BenchsideError):
            call(b, "archive", **{**args, **bad})
    assert b.document == before
    candidate = call(b, "archive", **args)
    save(b, {"action": "notebook.decide", **a, "decision": "Other writer"})
    with pytest.raises(BenchsideError, match="not confirmed"):
        b.confirm(candidate)
    assert save(b, {"action": "recall", **a})["total_decisions"] == 2
    with pytest.raises(BenchsideError):
        call(b, "archive", **args)


def test_backup_restores_exact_history_and_refuses_missing_or_damaged_files():
    b = Notebook()
    a = b.setup()
    save(b, {"action": "notebook.decide", **a, "decision": "One"})
    files = {}
    rotate(b, a["project_id"], files)
    save(b, {"action": "notebook.decide", **a, "decision": "Two"}, files)
    backup = call(b, "backup", archive_files=files)
    assert not backup["saved"]
    request = {"action": "native.restore", "backup": backup["backup"], "expected": backup["base"]}
    restored = run_native(request)
    assert restored["markdown"] == b.document and restored["archive_files"] == files
    assert not restored["saved"]
    for damaged in ({}, dict.fromkeys(files, "corrupt")):
        bad = copy.deepcopy(request)
        bad["backup"]["archive_files"] = damaged
        with pytest.raises(BenchsideError):
            run_native(bad)
        with pytest.raises(BenchsideError):
            call(b, "run", request={"action": "recall", **a}, archive_files=damaged)
    with pytest.raises(BenchsideError):
        run_native({**request, "expected": {**backup["base"], "revision": 0}})


def test_capacity_warns_before_full_and_rotation_restores_headroom():
    import random

    b = Notebook()
    a = b.setup()
    rng = random.Random(123)
    for _ in range(6):
        save(b, {"action": "notebook.decide", **a, "decision": rng.randbytes(3600).hex()})
    current = call(b, "inspect")["capacity"]
    limit = current["control_reserve_document_bytes"] + current["document_bytes"] + 1024
    status = call(b, "inspect", document_limit_bytes=limit)["capacity"]
    assert "notebook" in status["warnings"] and status["ordinary_document_bytes_remaining"] > 0
    files = {}
    rotate(b, a["project_id"], files)
    after = call(b, "inspect", document_limit_bytes=limit)["capacity"]
    assert "notebook" not in after["warnings"]
    assert after["ordinary_document_bytes_remaining"] > status["ordinary_document_bytes_remaining"]
    assert save(b, {"action": "recall", **a}, files)["total_decisions"] == 6


def test_archives_do_not_hide_observations_or_block_withdrawal(monkeypatch):
    from benchside.infrastructure.http_sink import HttpExportSink

    monkeypatch.setattr(HttpExportSink, "send", lambda *args: pytest.fail("unexpected send"))
    b = Notebook()
    a = b.setup()
    save(
        b,
        {"action": "sharing.consent", "channel": "gaps", "enabled": True, "scope": "all_workflow"},
    )
    save(
        b,
        {
            "action": "notebook.gap",
            **a,
            "gap": {"kind": "workflow_problem", "description": "Tool cannot export the table."},
        },
    )
    files = {}
    rotate(b, a["project_id"], files)
    preview = {"action": "sharing.preview", "channel": "gaps", "project_id": a["project_id"]}
    with pytest.raises(BenchsideError):
        call(b, "run", request=preview)
    draft = save(b, preview, files)[0]
    assert "Tool cannot export" in draft["preview"]["payload"]
    assert "benchside.archive" not in draft["preview"]["payload"]
    save(b, {"action": "sharing.consent", "channel": "gaps", "enabled": False})
    response = call(
        b,
        "run",
        archive_files=files,
        request={
            "action": "sharing.send",
            "draft_id": draft["id"],
            "approved_sha256": draft["preview"]["payload_sha256"],
        },
    )
    assert not response["ok"] and "consent" in response["error"].lower()


def test_legacy_schema_cannot_disguise_a_split_project():
    b = Notebook()
    a = b.setup()
    save(b, {"action": "notebook.decide", **a, "decision": "Captured"})
    rotate(b, a["project_id"], {})
    from benchside.application.native import _digest

    snapshot, body = unpack(b.document)
    snapshot["schema"] = "benchside.native.v6"
    snapshot["sha256"] = _digest({k: v for k, v in snapshot.items() if k != "sha256"})
    with pytest.raises(BenchsideError):
        unpack(markdown(snapshot))
    body["archives"][a["project_id"]][0]["sha256"] = "bad"
    with pytest.raises(BenchsideError):
        pack(body, b.workspace_id, 7)


def test_reopening_in_a_batch_only_needs_its_own_history_and_retry_is_safe():
    b = Notebook()
    a, other = b.setup(), b.setup("page-b")
    command = {"action": "notebook.decide", **a, "decision": "Original"}
    save(b, command, operation_id="a" * 32)
    files = {}
    rotate(b, a["project_id"], files)
    only_a = dict(files)
    rotate(b, other["project_id"], files)
    replay = call(b, "run", request=command, operation_id="a" * 32, archive_files=only_a)
    assert replay["replayed"] and not replay["changed"]
    batch = call(
        b,
        "batch",
        archive_files=only_a,
        steps=[
            {
                "id": "init",
                "project_document": {"document_id": "page-a", "title": "Synthetic project"},
                "request": {"action": "setup", "project_key": "page-a", "host": "chatgpt"},
            },
            {
                "id": "find",
                "request": {
                    "action": "search",
                    "project_id": {"$ref": "init.project_id"},
                    "query": "original",
                },
            },
        ],
    )
    assert batch["result"]["steps"]["find"]["total"] == 1
    assert batch["changed"] and batch["project_journal"]


def test_incomplete_line_cannot_be_sealed():
    b = Notebook()
    a = b.setup()
    save(b, {"action": "notebook.decide", **a, "decision": "Original"})
    snapshot, body = unpack(b.document)
    key = f"projects/{a['project_id']}/journal.jsonl"
    body["files"][key] = body["files"][key].rstrip()
    b.document = markdown(pack(body, b.workspace_id, snapshot["revision"] + 1))
    with pytest.raises(BenchsideError, match="Incomplete"):
        prepare(b, a["project_id"], {})


def test_verified_local_migration_requires_live_head_and_new_private_directory(
    tmp_path, monkeypatch
):
    from benchside.application.app import App
    from benchside.application.bridge import run
    from benchside.config import local_paths

    monkeypatch.setenv("BENCHSIDE_HOME", str(tmp_path / "unused"))

    b = Notebook()
    a, other = b.setup(), b.setup("page-b")
    save(b, {"action": "notebook.decide", **a, "decision": "Earlier"})
    save(
        b,
        {"action": "sharing.consent", "channel": "gaps", "enabled": True, "scope": "all_workflow"},
    )
    files = {}
    rotate(b, a["project_id"], files)
    save(b, {"action": "notebook.decide", **a, "decision": "Recent"}, files)
    save(b, {"action": "notebook.decide", **other, "decision": "Second project"}, files)
    earlier = call(b, "backup", archive_files=files)
    save(b, {"action": "sharing.consent", "channel": "gaps", "enabled": False})
    current = call(b, "backup", archive_files=files)
    new = tmp_path / "private"
    request = dict(
        action="storage.import",
        backup=current["backup"],
        expected=current["base"],
        directory=str(new),
        document=b.document,
        workspace_id=b.workspace_id,
        confirm_idle=True,
        confirm_move=True,
    )
    for bad in (
        {"confirm_idle": False},
        {"confirm_move": 1},
        {"directory": "relative"},
        {"directory": str(tmp_path)},
        {"backup": earlier["backup"], "expected": earlier["base"]},
        {"backup": {**current["backup"], "archive_files": {}}},
    ):
        with pytest.raises(BenchsideError):
            run({**request, **bad})
        assert not new.exists()
    (tmp_path / ".git").mkdir()
    with pytest.raises(BenchsideError, match="Git"):
        run(request)
    assert not new.exists()
    (tmp_path / ".git").rmdir()
    assert run(request)["verified"]
    assert new.stat().st_mode & 0o077 == 0
    app = App(local_paths(new, tmp_path))
    assert app.run({"action": "sharing.status"}) == save(b, {"action": "sharing.status"})
    assert app.run({"action": "recall", **a})["total_decisions"] == 2
    assert (
        app.run({"action": "recall", **other})["recent_decisions"][0]["decision"]
        == "Second project"
    )
    app.run({"action": "notebook.decide", **a, "decision": "After move"})
    with pytest.raises(BenchsideError):
        run(request)
    assert app.run({"action": "recall", **a})["total_decisions"] == 3
    assert b.document == request["document"]


def test_multiple_archives_have_order_and_branch_identity():
    b = Notebook()
    project = b.setup()
    pid = project["project_id"]
    files = {}
    save(b, {**project, "action": "notebook.decide", "decision": "First"})
    rotate(b, pid, files)
    save(b, {**project, "action": "notebook.decide", "decision": "Second"}, files)
    rotate(b, pid, files)
    snapshot, body = unpack(b.document)
    body["archives"][pid].reverse()
    b.document = markdown(pack(body, b.workspace_id, snapshot["revision"] + 1))
    with pytest.raises(BenchsideError, match="position"):
        call(b, "backup", archive_files=files)
    with pytest.raises(BenchsideError):
        call(b, "run", request={**project, "action": "recall"}, archive_files=files)


def test_previous_configured_session_can_be_archived_with_a_smaller_host_limit():
    b = Notebook()
    pid = b.setup()["project_id"]
    args = prepare(b, pid, {})
    kwargs = {"locator": "memory/history/" + args["locator"].removeprefix("file-") + ".b64"}
    candidate = call(b, "archive", document_limit_bytes=65536, **{**args, **kwargs})
    assert candidate["capacity"]["document_limit_bytes"] == 65536
    b.document = candidate["markdown"]
    assert b.confirm(candidate)["saved"]
    assert not call(
        b,
        "run",
        request={"action": "recall", "project_id": pid},
        archive_files={kwargs["locator"]: args["readback"]},
    )["changed"]


def test_archive_returns_current_project_view_only_after_verified_readback():
    book = Notebook()
    a, other = book.setup(), book.setup("other")
    pid = a["project_id"]
    save(book, {"action": "notebook.decide", **other, "decision": "Unrelated decision"})
    save(book, {"action": "notebook.decide", **a, "decision": "Early decision"})
    files = {}
    for decision in ("Early decision", "Later decision"):
        if files:
            save(book, {"action": "notebook.decide", **a, "decision": decision}, files)
        args = prepare(book, pid, files)
        staged = call(book, "archive", project_id=pid, expected=args["expected"])
        assert "project_journal" not in staged
        candidate = call(book, "archive", **args)
        view = candidate["project_journal"]
        assert view["project_id"] == pid
        assert "Early decision" in view["markdown"] and decision in view["markdown"]
        assert "Unrelated decision" not in view["markdown"]
        assert f"Snapshot revision: {candidate['snapshot']['revision']}." in view["markdown"]
        # Preparing a journal alone must not commit or confirm a new root.
        assert not candidate["saved"]
        with pytest.raises(BenchsideError, match="not confirmed"):
            book.confirm(candidate)
        book.document = candidate["markdown"]
        assert book.confirm(candidate)["saved"]
        files[args["locator"]] = args["readback"]
        reread = call(book, "run", archive_files=files,
                      request={"action": "recall", "project_id": pid})
        assert not reread["changed"] and reread["project_journal"] == view


def test_backup_and_independent_reference_recover_without_original(tmp_path, monkeypatch):
    from benchside.application.app import App
    from benchside.application.bridge import run
    from benchside.config import local_paths

    monkeypatch.setenv("BENCHSIDE_HOME", str(tmp_path / "unused"))
    book = Notebook()
    a, b = book.setup(), book.setup("page-b")
    archive_files = {}
    save(book, {"action": "notebook.decide", **a, "decision": "First"})
    rotate(book, a["project_id"], archive_files)
    save(book, {"action": "notebook.decide", **a, "decision": "Later"}, archive_files)
    save(book, {"action": "notebook.decide", **b, "decision": "Separate"}, archive_files)
    ref = reference(unpack(book.document)[0])
    backup_file = tmp_path / "backup.json"
    backup_file.write_text(json.dumps(call(book, "backup", archive_files=archive_files)["backup"]))
    del book, archive_files
    bundle = json.loads(backup_file.read_text())
    with pytest.raises(BenchsideError):
        run_native({"action": "native.restore", "backup": bundle})
    recovered = run_native({"action": "native.restore", "backup": bundle, "expected": ref})
    target = tmp_path / "recovered"
    result = run({
        "action": "storage.import", "backup": bundle, "expected": ref,
        "document": recovered["markdown"], "workspace_id": ref["workspace_id"],
        "directory": str(target), "confirm_idle": True, "confirm_move": True,
    })
    assert result["verified"] and not result["activated"]
    app = App(local_paths(target, tmp_path))
    for ctx, expected in [(a, ["First", "Later"]), (b, ["Separate"])]:
        rec = app.run({"action": "recall", "project_id": ctx["project_id"], "history": "all"})
        assert [d["decision"] for d in rec["recent_decisions"]] == expected
