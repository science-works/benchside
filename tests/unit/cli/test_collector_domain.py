"""Domain migration uses direct requests and preserves reviewed destinations."""

import hashlib
import io
import json

import pytest

from benchside.application.bridge import run as app_run
from benchside.application.metascience import Metascience, StudyClient
from benchside.application.sharing import SharingFlow
from benchside.cli.runtime import current_paths
from tests.unit.cli.test_bench_cli import env as env  # noqa: PLC0414

COLLECTOR = "https://ingest.benchside.scienceworks.org"
LEGACY = "https://ingest.benchside.science.works"
CHANNELS = ("gaps", "feedback", "usage", "surveys", "activity", "studies")


@pytest.fixture
def requests(monkeypatch):
    """All transport is stubbed; no test can contact either production hostname."""
    seen = []

    class Stub:
        def open(self, request, timeout):
            seen.append(request)
            if request.get_method() == "GET":
                result = io.BytesIO(b'{"studies":[]}')
                result.status = 200
            else:
                data = json.loads(request.data)
                result = io.BytesIO(json.dumps({
                    "status": "stored",
                    "sha256": hashlib.sha256(request.data).hexdigest(),
                    "received_at": "2026-12-03T12:00:00Z",
                    "observations": len(data["observations"]),
                }).encode())
                result.status = 201
            return result

    monkeypatch.setattr("benchside.infrastructure.http_sink.build_opener", lambda *_: Stub())
    for channel in CHANNELS:
        monkeypatch.delenv(f"BENCHSIDE_{channel.upper()}_ENDPOINT", raising=False)
    return seen


def destination(paths, channel):
    if channel == "studies":
        return StudyClient().transport.destination
    if channel in {"surveys", "activity"}:
        return Metascience(paths)._sink(channel).destination
    return SharingFlow(paths)._get_sink(channel).destination


@pytest.mark.parametrize("channel", CHANNELS)
def test_defaults_use_the_new_host_without_connecting(paths, requests, channel):
    assert destination(paths, channel) == f"{COLLECTOR}/v1/{channel}"
    assert requests == []
    assert not paths.home.exists()


@pytest.mark.parametrize("channel", CHANNELS)
def test_explicit_legacy_endpoints_are_preserved(paths, monkeypatch, requests, channel):
    endpoint = f"{LEGACY}/v1/{channel}"
    monkeypatch.setenv(f"BENCHSIDE_{channel.upper()}_ENDPOINT", endpoint)
    assert destination(paths, channel) == endpoint
    assert requests == []


def test_connection_check_directly_gets_the_new_host_without_submission(requests):
    result = app_run({"action": "connection.check"})
    assert result["endpoint"] == f"{COLLECTOR}/v1/studies"
    assert result["submitted"] is False
    assert len(requests) == 1
    assert requests[0].full_url == result["endpoint"]
    assert requests[0].get_method() == "GET"
    assert requests[0].data is None


def test_cli_previews_then_directly_sends_exact_bytes_to_new_host(env, requests):
    run, _, _ = env
    assert run("sitting", "open", "--persona", "pi")[0] == 0
    assert run("gap", "missing_index", "--question", "Synthetic booking information")[0] == 0
    assert run("share", "grant", "--kinds", "missing_index")[0] == 0
    code, preview = run("share", "preview")
    assert code == 0 and f"{COLLECTOR}/v1/gaps" in preview
    flow = SharingFlow(current_paths())
    draft = flow.drafts()[0]
    assert requests == []
    assert run("share", "send", "--draft", draft["id"], "--approve-sha256", "wrong")[0] != 0
    assert requests == []
    assert run("share", "send", "--draft", draft["id"], "--approve-sha256",
               draft["preview"]["payload_sha256"])[0] == 0
    assert len(requests) == 1
    assert requests[0].full_url == f"{COLLECTOR}/v1/gaps"
    assert requests[0].get_method() == "POST"
    assert requests[0].data == draft["preview"]["payload"].encode("utf-8")
    assert flow.history()[0]["payload_sha256"] == hashlib.sha256(requests[0].data).hexdigest()


def test_old_draft_needs_new_destination_review_before_sending(env, monkeypatch, requests):
    run, _, _ = env
    monkeypatch.setenv("BENCHSIDE_GAPS_ENDPOINT", f"{LEGACY}/v1/gaps")
    assert run("sitting", "open", "--persona", "pi")[0] == 0
    assert run("gap", "missing_index", "--question", "Synthetic booking information")[0] == 0
    assert run("share", "grant", "--kinds", "missing_index")[0] == 0
    assert run("share", "preview")[0] == 0
    flow = SharingFlow(current_paths())
    old = flow.drafts()[0]
    monkeypatch.delenv("BENCHSIDE_GAPS_ENDPOINT")
    code, refusal = run("share", "send", "--draft", old["id"], "--approve-sha256",
                        old["preview"]["payload_sha256"])
    assert code != 0 and "destination" in refusal
    assert requests == [] and flow.history() == []
    assert flow.load(old["id"]).preview.destination == f"{LEGACY}/v1/gaps"
    assert run("share", "preview", "--replace-draft", old["id"])[0] == 0
    new = flow.drafts()[0]
    assert new["preview"]["destination"] == f"{COLLECTOR}/v1/gaps"
    assert new["preview"]["payload"] == old["preview"]["payload"]
    assert requests == []
    assert run("share", "send", "--draft", new["id"], "--approve-sha256",
               new["preview"]["payload_sha256"])[0] == 0
    assert len(requests) == 1 and requests[0].full_url == new["preview"]["destination"]
