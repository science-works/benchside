# Benchside 0.4.5

This release makes setup shorter and helps research discussions lead to checked
work, saved decisions and useful next steps.

- First setup asks where to store your records, verifies the chosen route, then
  asks one participation question covering the five independent choices.
  Existing stores keep their settings; optional profile and conversation-source
  questions come later when relevant.
- Research roles can offer bounded checks on accessible files, distinguish a
  proposed analysis from one actually run, and preserve private evidence such as
  commands, versions and checksums. The results discussant considers whether
  another reasonable analysis recipe could change the conclusion.
- A decision can lead to a proposed edit or analysis plan. Researcher wording
  remains separate from model suggestions. At a useful pause the agent can
  suggest one relevant next role. Workflow reports can describe workaround
  outcomes and dataset download dates without inventing success or a version.
- Returning to a project for recall is read-only. Session setup is deferred until
  recording new work. Reopening an unchanged local project also no longer
  regenerates its ODT/Markdown copies; actual saves and title changes still do.

Readable documents remain generated views: edits to them do not update the
notebook, and later genuine saves can replace those edits. Use `records.export`
when a reading copy needs to be regenerated without adding a research record.
Claude's Google Docs route remains experimental when it transfers the notebook
as inline text. A chat-specific pause on sends does not turn off saved
participation preferences; later chats still require normal submission approval.

## Update

For a local installation, use `uv tool upgrade benchside` or
`python -m pip install --upgrade benchside` in the existing environment, then
rerun the same `bench setup` command to refresh the installed skill. Preserve the
existing record location and reopen your project; do not repeat onboarding.

For a hosted app, update the existing plugin with the matching 0.4.5 archive,
then start a fresh chat. The Claude plugin ZIP is
`benchside-claude-plugin-0.4.5.zip`; the standalone Claude skill is
`benchside-claude-0.4.5.zip`; the OpenAI/portable plugin is
`benchside-plugin-0.4.5.zip`.

There is no storage or submission-format migration and no receiver deployment.
The release remains compatible with 0.4.3/0.4.4 stores. Sharing permissions are
unchanged and nothing is sent during setup. Public directory listings are a
separate submission process from these downloadable packages.

## Validation

The reviewed changes pass 701 tests and CI on Python 3.11 and 3.14. Fresh
ChatGPT and OpenCode checks confirmed exact recall without changing stored
records, and a subsequent OpenCode save opened one session and refreshed the
reading copy. The final installed Claude 0.4.5 package also passed fresh setup,
verified saving and exact fresh-chat recall without changing the notebook.
Package checks exercise all eight roles, fresh-process persistence,
readable exports and dependency integrity. See the
[acceptance notes](acceptance-beta-feedback-2026-11-30.md) for test boundaries.
