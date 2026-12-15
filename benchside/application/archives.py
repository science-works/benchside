"""Lossless private project archives. The guarded root is the only commit point.

The host owns all files. Archive objects are immutable, never paths to open here.
Each is bound to one workspace, project and predecessor. A failed staged change
can strand an unreferenced private file but cannot truncate the current journal.
"""

import base64
import hashlib
import re
import zlib

from benchside.domain.shared.error import ValidationError
from benchside.domain.shared.model.ids import user_project_id

ARCHIVE_SCHEMA = "benchside.archive.v1"
BACKUP_SCHEMA = "benchside.backup.v1"
# Bound expansion before doing any work on untrusted compressed files.
MAX_ARCHIVED_BYTES = 32 * 1024 * 1024


def _fail(message):
    raise ValidationError(message, code="native_archive_invalid")


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _journal(project):
    return f"projects/{project}/journal.jsonl"


def _locators(body):
    return {part["locator"] for parts in body.get("archives", {}).values() for part in parts}


def validate_index(body):
    if "archives" not in body:
        return
    index = body["archives"]
    if not isinstance(index, dict) or not index:
        _fail("Invalid private archive index")
    seen = {entry["document_id"] for entry in body["projects"].values()}
    digests = set()
    size = 0
    for project, parts in index.items():
        if project not in body["projects"] or not isinstance(parts, list) or not parts:
            _fail("Unknown project or empty archive list")
        for part in parts:
            if not isinstance(part, dict) or set(part) != {"locator", "sha256", "bytes"}:
                _fail("Invalid private archive reference")
            locator, digest = part["locator"], part["sha256"]
            if (
                not isinstance(digest, str)
                or not re.fullmatch("[a-f0-9]{64}", digest)
                or not isinstance(locator, str)
                or not (
                    re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,255}", locator)
                    or locator == f"memory/history/{digest}.b64"
                )
                or locator in seen
                or digest in digests
                or type(part["bytes"]) is not int
                or part["bytes"] <= 0
            ):
                _fail("Invalid or duplicated archive reference")
            seen.add(locator)
            digests.add(digest)
            size += part["bytes"]
    if size > MAX_ARCHIVED_BYTES:
        _fail("Archive limit reached. Preserve the backup and move to larger private storage.")


def _owner(name, text):
    from benchside.application.native import _loads

    if name.startswith("app-sessions/"):
        return _loads(text)["project_id"]
    if name.startswith("projects/p-"):
        return name.split("/")[1]
    return None


def _project_files(body, project):
    return {name: text for name, text in body["files"].items() if _owner(name, text) == project}


def _read_part(text, part, workspace, project, previous, config):
    from benchside.application.native import (
        MAX_DOCUMENT_BYTES,
        MAX_STATE_BYTES,
        _check_files,
        _loads,
    )

    if (
        not isinstance(text, str)
        or len(text.encode()) > MAX_DOCUMENT_BYTES
        or _sha(text) != part["sha256"]
        or part["bytes"] > MAX_STATE_BYTES
    ):
        _fail(
            "Missing or damaged project archive. Recover the exact private file before continuing."
        )
    try:
        decoder = zlib.decompressobj()
        raw = decoder.decompress(base64.b64decode(text, validate=True), part["bytes"] + 1)
        if len(raw) != part["bytes"] or not decoder.eof or decoder.unused_data:
            _fail("Invalid project archive length")
        data = _loads(raw.decode())
        if (
            not isinstance(data, dict)
            or data.keys() != {"schema", "workspace_id", "project_id", "previous", "files"}
            or (data["schema"], data["workspace_id"], data["project_id"], data["previous"])
            != (ARCHIVE_SCHEMA, workspace, project, previous)
        ):
            _fail("Archive belongs to a different notebook, project or position")
        files = data["files"]
        if (
            not isinstance(files, dict)
            or not files
            or any(
                name != _journal(project) and not name.startswith("app-sessions/") for name in files
            )
        ):
            _fail("Archive contains unexpected files")
        _check_files({**files, f"app-projects/{project}.json": config})
        if _project_files(data, project) != files:
            _fail("Archive contains a session from a different project")
        return files
    except (ValueError, KeyError, TypeError, AttributeError, zlib.error, RecursionError) as err:
        raise ValidationError(
            "Invalid private project archive", code="native_archive_invalid"
        ) from err


def history(body, workspace, documents, projects):
    """Reassemble only the requested immutable prefixes, in their committed order."""
    if not isinstance(documents, dict):
        _fail("Provide archive_files keyed by stored locator")
    combined = {}
    for project in projects:
        previous = None
        journal = _journal(project)
        for part in body.get("archives", {}).get(project, []):
            files = _read_part(
                documents.get(part["locator"]),
                part,
                workspace,
                project,
                previous,
                body["files"][f"app-projects/{project}.json"],
            )
            previous = part["sha256"]
            for name, text in files.items():
                if name == journal:
                    if not text.endswith("\n"):
                        _fail("Incomplete project journal. Preserve the original files.")
                    combined[name] = combined.get(name, "") + text
                elif name in combined or name in body["files"]:
                    _fail("A historical session appears more than once")
                else:
                    combined[name] = text
    return combined


def mount(body, workspace, request, command):
    """Global previews need the complete observation and usage ledgers.

    Restrict ordinary calls to the named project. A resolved batch reference
    can only select a known setup target, otherwise require the full history.
    """
    from benchside.application.native import _commands

    index = body.get("archives", {})
    if not index:
        return {}, {}
    projects = set()
    setup_targets = set()
    try:
        for i, item in enumerate(_commands(command)):
            action = item["action"]
            if action in {"sharing.preview", "sharing.drafts", "sharing.send"}:
                projects.update(body["projects"])
            target = item.get("project_id")
            if isinstance(target, dict):
                # Reusing an earlier setup result selects the same project.
                # Other references are only known at execution time.
                if set(target) != {"$ref"} or target["$ref"] not in setup_targets:
                    projects.update(body["projects"])
            elif target:
                projects.add(user_project_id(target).root)
            elif action == "setup":
                key = item.get("project_key")
                if isinstance(key, dict):
                    projects.update(body["projects"])
                else:
                    projects.update(
                        pid for pid, doc in body["projects"].items() if doc["document_id"] == key
                    )
            if action == "setup" and command["action"] == "batch":
                setup_targets.add(command["steps"][i]["id"] + ".project_id")
    except (KeyError, ValueError, AttributeError, TypeError) as err:
        raise ValidationError("Invalid project or batch for archive retrieval") from err
    # Keep other projects' active journals in the guarded root. Do not
    # materialise or replay them in this call's disposable work directory.
    inactive = body["projects"].keys() - projects
    hidden = {name: text for name, text in body["files"].items() if _owner(name, text) in inactive}
    return history(body, workspace, request.get("archive_files", {}), projects), hidden


def join(files, prefixes):
    return {**files, **{name: text + files.get(name, "") for name, text in prefixes.items()}}


def detach(files, prefixes, hidden):
    """Keep new appends only. Refuse any mutation of already archived bytes."""
    for name, prefix in prefixes.items():
        if name not in files or not files[name].startswith(prefix):
            _fail("Historical files changed during recording. Preserve the original notebook.")
        tail = files.pop(name)[len(prefix) :]
        if tail:
            if not name.endswith("/journal.jsonl"):
                _fail("Cannot change an archived session")
            files[name] = tail
    if files.keys() & hidden.keys():
        _fail("A different project changed during recording. Preserve the original notebook.")
    return {**hidden, **files}


def backup(snapshot, body, documents):
    from benchside.application.native import reference

    if not isinstance(documents, dict) or set(documents) != _locators(body):
        _fail("A complete backup needs exactly the archive files listed by native.inspect")
    history(body, snapshot["workspace_id"], documents, body.get("archives", {}))
    return {
        "saved": False,
        "base": reference(snapshot),
        "backup": {
            "schema": BACKUP_SCHEMA,
            "snapshot": snapshot,
            "archive_files": documents.copy(),
        },
    }


def verify(bundle, expected):
    from benchside.application.native import reference, unpack

    if (
        not isinstance(bundle, dict)
        or set(bundle) != {"schema", "snapshot", "archive_files"}
        or bundle["schema"] != BACKUP_SCHEMA
    ):
        _fail("Read back the complete private Benchside backup")
    snapshot, body = unpack(bundle["snapshot"])
    if reference(snapshot) != expected:
        _fail("The backup does not match the expected notebook revision and checksum")
    backup(snapshot, body, bundle["archive_files"])
    return snapshot, body


def restore(request):
    from benchside.application.native import markdown

    bundle = request.get("backup")
    snapshot, _ = verify(bundle, request.get("expected"))
    return {
        "saved": False,
        "snapshot": snapshot,
        "markdown": markdown(snapshot),
        "archive_files": bundle["archive_files"],
    }


def archive(request, snapshot, body, limit):
    from benchside.application.native import (
        _capacity,
        _compact_operations,
        _json,
        _require_headroom,
        markdown,
        pack,
        reference,
    )

    project = request.get("project_id")
    base = reference(snapshot)
    if (
        not isinstance(project, str)
        or project not in body["projects"]
        or request.get("expected") != base
    ):
        _fail("Select the registered project and reread the current notebook before archiving")
    files = _project_files(body, project)
    if not files:
        _fail("This project has no new history to archive")
    if _journal(project) in files and not files[_journal(project)].endswith("\n"):
        _fail("Incomplete project journal. Preserve the original files.")
    parts = body.get("archives", {}).get(project, [])
    previous = parts[-1]["sha256"] if parts else None
    raw = _json(
        {
            "schema": ARCHIVE_SCHEMA,
            "workspace_id": base["workspace_id"],
            "project_id": project,
            "previous": previous,
            "files": files,
        }
    ).encode()
    if "readback" not in request:
        text = base64.b64encode(zlib.compress(raw)).decode("ascii")
        if len(text) > limit:
            _fail(
                "Archive does not fit this host. Keep the notebook and use a larger private store."
            )
        return {
            "saved": False,
            "changed": False,
            "base": base,
            "archive_file": text,
            "sha256": _sha(text),
        }

    # Require a complete, independently read backup and actual archive readback
    # before there is even a candidate root the host could commit.
    verify(request.get("backup"), base)
    text = request["readback"]
    if not isinstance(text, str) or len(text.encode()) > limit:
        _fail("Invalid archive readback")
    part = {"sha256": _sha(text), "locator": request.get("locator"), "bytes": len(raw)}
    body.setdefault("archives", {}).setdefault(project, []).append(part)
    validate_index(body)
    if (
        _read_part(
            text,
            part,
            base["workspace_id"],
            project,
            previous,
            body["files"][f"app-projects/{project}.json"],
        )
        != files
    ):
        _fail("The staged archive does not match the current project history")
    for name in files:
        del body["files"][name]
    _compact_operations(body, all_results=True)
    candidate = pack(body, base["workspace_id"], base["revision"] + 1, limit=limit)
    _require_headroom(body, candidate, limit=limit)
    return {
        "changed": True,
        "saved": False,
        "base": base,
        "snapshot": candidate,
        "markdown": markdown(candidate),
        "capacity": _capacity(body, candidate, limit),
    }


def import_local(request):
    """Make a verified copy in a new store. Never activate it or edit the source."""
    from pathlib import Path

    from benchside.application.native import _capture, _restore, reference, run_native
    from benchside.infrastructure.files import atomic_json
    from benchside.infrastructure.storage_layout import MARKER

    if request.get("confirm_idle") is not True or request.get("confirm_move") is not True:
        _fail("Pause all notebook writers and confirm the move to a new private folder")
    directory = request.get("directory")
    if not isinstance(directory, str) or not Path(directory).is_absolute():
        _fail("Choose an absolute path for a new private folder")
    root = Path(directory)
    if root.is_symlink() or root.exists() or not root.parent.is_dir() or ".." in root.parts:
        _fail("Choose a new, unused folder in an existing private directory")
    root = root.resolve()
    if any(
        (p / ".git").exists() or (p / MARKER).exists() or (p / "app-projects").exists()
        for p in root.parents
    ):
        _fail("Choose a private location outside Git and existing Benchside stores")
    # A stale backup could resurrect revoked grants. Bind the move to a
    # separately fetched current document and an independently recorded head.
    run_native({**request, "action": "native.confirm"})
    bundle = request.get("backup")
    snapshot, body = verify(bundle, request["expected"])
    prefix = history(
        body, snapshot["workspace_id"], bundle["archive_files"], body.get("archives", {})
    )
    files = join(body["files"], prefix)
    root.mkdir(mode=0o700, exist_ok=False)
    # Publish the layout marker only after an exact readback. If the disk
    # fails, the source is unchanged and this folder is never selected.
    agent = root / "agent"
    agent.mkdir(mode=0o700)
    _restore(files, agent)
    if _capture(agent) != files:
        _fail("Local verification failed. Keep using the original notebook.")
    atomic_json(root / MARKER, {"version": 1, "agent": "agent", "researcher": "researcher"})
    return {
        "verified": True,
        "activated": False,
        "storage": str(root),
        "base": reference(snapshot),
        "projects": list(body["projects"]),
    }
