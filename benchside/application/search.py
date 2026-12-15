"""Read-only, deterministic search over one project's original event stream."""

import unicodedata
from collections import defaultdict

from benchside.domain.consultation.event.closed import ConsultationClosed
from benchside.domain.consultation.event.critique_raised import CritiqueRaised
from benchside.domain.consultation.event.critique_resolved import CritiqueResolved
from benchside.domain.consultation.event.decision_recorded import DecisionRecorded
from benchside.domain.consultation.event.gap_observed import GapObserved
from benchside.domain.consultation.event.hypothesis_stated import HypothesisStated
from benchside.domain.consultation.event.question import QuestionAnswered, QuestionRecorded
from benchside.domain.consultation.event.research_recorded import ResearchRecorded
from benchside.domain.shared.error import ValidationError
from benchside.domain.shared.model.ids import user_project_id

KINDS = ("decision", "question", "record", "hypothesis", "critique", "gap", "outcome")


# Keep structured values in the returned entry, but only index prose. For
# instance, a match on "researcher" must not come from researcher_reported.
_METADATA = {
    "id", "supersedes", "kind", "basis", "labels", "workaround_status", "state",
    "resolution", "flaw",
}


def _normalise(text):
    # Fold accents and dash typography for lookup only. Never modify stored text.
    chars = unicodedata.normalize("NFKD", text.casefold())
    folded = "".join(
        "-" if unicodedata.category(ch) == "Pd" else ch
        for ch in chars if not unicodedata.combining(ch)
    )
    return " ".join(folded.split())


def _strings(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if key not in _METADATA:
                yield from _strings(item)
    elif isinstance(value, list):
        for item in value:
            yield from _strings(item)
    elif isinstance(value, str):
        yield value


def _entries(journal, project_id):
    """Keep a question with its answer and mark replaced claims even across archives."""
    entries = {}
    replacements = defaultdict(list)
    for event in journal.read(project_id):
        if getattr(event, "project_id", None) != project_id:
            continue
        match event:
            case DecisionRecorded():
                kind, key = "decision", event.decision_id
                fields = ("decision", "rationale", "supersedes")
            case HypothesisStated():
                kind, key = "hypothesis", event.hypothesis_id
                fields = ("statement", "supersedes")
            case ResearchRecorded():
                kind, key, fields = "record", event.record.id, ("record",)
            case QuestionRecorded():
                kind, key, fields = "question", event.question.id, ("question",)
            case CritiqueRaised():
                kind, key, fields = "critique", event.critique_id, ("target",)
            case GapObserved():
                kind, key, fields = "gap", event.observation_id, ("gap", "basis")
            case ConsultationClosed():
                kind, key, fields = "outcome", event.consultation_id, ("state", "detail")
            case QuestionAnswered():
                if row := entries.get(("question", event.question_id)):
                    row["item"]["answer"] = event.answer
                continue
            case CritiqueResolved():
                if row := entries.get(("critique", event.critique_id)):
                    row["item"]["resolution"] = event.resolution.value
                continue
            case _:
                continue
        item = event.model_dump(mode="json", include=set(fields))
        if kind in {"question", "record"}:
            item = item[kind]
        if old := item.get("supersedes"):
            replacements[kind, old].append(key)
        entries[kind, key] = {
            "kind": kind,
            "id": key,
            "recorded_at": event.recorded_at.isoformat(),
            "item": item,
        }
    for entry_key, row in reversed(entries.items()):
        if entry_key in replacements:
            row["superseded_by"] = replacements[entry_key]
        yield row


def search(journal, project_id, *, query, kind=None, limit=5, offset=0):
    project_id = user_project_id(project_id.root)
    if not isinstance(query, str) or not query.strip() or len(query) > 256:
        raise ValidationError("Search needs 1–256 characters of text")
    if kind is not None and kind not in KINDS:
        raise ValidationError("Search kind must be one of " + ", ".join(KINDS))
    if type(limit) is not int or not 1 <= limit <= 20 or type(offset) is not int or offset < 0:
        raise ValidationError("Use a search limit of 1–20 and a non-negative integer offset")
    phrase = _normalise(query)
    if not phrase:
        raise ValidationError("Search needs searchable text")
    terms = phrase.split()
    matches = []
    for row in _entries(journal, project_id):
        if kind and row["kind"] != kind:
            continue
        if query.strip().casefold() == row["id"].casefold():
            matches.append((True, row))
            continue
        fields = [_normalise(s) for s in _strings(row["item"])]
        if all(any(term in field for field in fields) for term in terms):
            matches.append((any(phrase in field for field in fields), row))
    matches.sort(key=lambda pair: pair[0], reverse=True)
    return {
        "project_id": project_id.root,
        "total": len(matches),
        "matches": [row for _, row in matches[offset : offset + limit]],
        "next_offset": offset + limit if offset + limit < len(matches) else None,
    }
