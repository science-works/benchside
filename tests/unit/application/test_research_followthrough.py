"""Evidence and follow-through use existing records without entering sharing payloads."""

import hashlib
import json
import subprocess
import sys

import pytest

from benchside.application.app import App
from benchside.application.sharing import SharingFlow
from benchside.domain.export.model.wire import validate_payload
from tests.unit.application.test_native import Notebook
from tests.unit.application.test_sharing import Collector


@pytest.mark.parametrize("storage", ["local", "native"])
def test_executed_check_and_exact_decision_survive_fresh_role_handoff(paths, tmp_path, storage):
    script = tmp_path / "check.py"
    script.write_text("print('synthetic check: 2 of 4 above threshold')\n")
    run = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=True)
    digest = hashlib.sha256(script.read_bytes()).hexdigest()
    details = [
        f"Executed: {sys.executable} {script}",
        f"Observed output: {run.stdout.strip()}",
        f"Script SHA-256: {digest}",
        "Synthetic check only; population inference has not been verified.",
    ]
    if storage == "native":
        notebook = Notebook()
        created = notebook.setup()

        def dispatch(request):
            result = notebook.run(request)
            assert result["ok"], result
            return result["result"]
    else:
        dispatch = App(paths).run
        created = dispatch({"action": "setup", "project_key": "synthetic-followthrough"})
    context = {key: created[key] for key in ("project_id", "session_id")}
    start = dispatch({"action": "start", "role": "results-meeting", **context})
    sitting = {**context, "sitting_id": start["sitting"]["id"]}
    evidence = dispatch(
        {
            "action": "record",
            **sitting,
            "record": {
                "kind": "results",
                "summary": "A bounded synthetic check ran",
                "details": details,
                "sources": [str(script)],
            },
        }
    )
    wording = "Report both recipes; do not pick the more flattering result."
    decision = dispatch({"action": "decide", **sitting, "decision": wording})
    dispatch({"action": "question", **sitting, "question": "Which assumptions remain untested?"})
    dispatch(
        {
            "action": "record",
            **sitting,
            "record": {
                "kind": "results",
                "summary": "Proposed README update, not applied",
                "details": [
                    f"Draft based on decision {decision['recorded']}: compare both recipes."
                ],
                "sources": [],
            },
        }
    )
    if storage == "native":
        restored = Notebook()
        restored.document, restored.workspace_id = notebook.document, notebook.workspace_id
        notebook = restored
    else:
        dispatch = App(paths).run
    handoff = dispatch({"action": "start", "role": "repro-check", **context})
    recalled = handoff["recall"]
    record = next(r for r in recalled["recent_records"] if r["id"] == evidence["recorded"])
    assert record["sources"] == [str(script)]
    assert record["details"] == details
    assert recalled["recent_decisions"][0]["decision"] == wording
    assert recalled["recent_decisions"][0]["rationale"] == ""
    assert "Which assumptions remain untested?" in recalled["open_questions"]
    assert len(recalled["open_sittings"]) == 2  # A handoff does not close paused work.


@pytest.mark.parametrize(
    "status,outcome",
    [
        ("researcher_tried", "Tried a manual mapping; it did not resolve the mismatch."),
        (
            "researcher_reported_helpful",
            "The mapping helped partly; dates still need manual checks.",
        ),
        (None, "Suggested a mapping; the outcome is not yet known."),
    ],
)
def test_dated_dataset_and_workaround_outcome_preserved_without_private_provenance(
    paths, status, outcome
):
    app = App(paths)
    created = app.run({"action": "setup", "project_key": "synthetic-context"})
    context = {key: created[key] for key in ("project_id", "session_id")}
    private = [
        "private-scientific-output-42",
        "/private/research/analysis.py",
        "abc123-private-hash",
    ]
    app.run(
        {
            "action": "notebook.record",
            **context,
            "record": {
                "kind": "evidence",
                "summary": private[0],
                "details": [private[2]],
                "sources": [private[1]],
            },
        }
    )
    gap = {
        "kind": "workflow_problem",
        "description": "A public dataset lacks column documentation.",
        "context": {
            "dataset_name": "Synthetic public dataset",
            "dataset_version": "No release stated; downloaded 2026-11-20",
            "workaround": outcome,
        },
    }
    if status:
        gap["workaround_status"] = status
    app.run({"action": "notebook.gap", **context, "gap": gap, "basis": "researcher_reported"})
    collector = Collector("gaps")
    flow = SharingFlow(paths, sinks={"gaps": collector})
    flow.set_consent("gaps", True, scope="all_workflow")
    draft = flow.prepare("gaps", project_id=context["project_id"])[0]
    payload = validate_payload(draft.preview.payload)
    assert payload["observations"][0]["gap"] == {**gap, "labels": []}
    assert not collector.sent
    assert all(value not in draft.preview.payload for value in private)
    assert "sources" not in json.dumps(payload)
