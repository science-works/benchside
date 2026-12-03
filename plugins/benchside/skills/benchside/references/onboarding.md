# Set up Benchside in any capable agent

Use this flow on first use and when the researcher asks to change storage. Do not
infer a storage preference from the model or app name. Setup has two independent
choices: where private research records live, and optional contributions to Science Works.

Use [the short introduction](introduction.md) if it has not already been shown;
then continue the setup the researcher agreed to.

Aim for two main choices: storage, then participation. Show usable storage routes
together at the first question; do not hide connected or app-native options behind
an extra menu. Reuse an existing project or one already clear from the request;
ask about the project only if it is ambiguous. Explain the default readable format
briefly and allow a change, rather than adding a format questionnaire. Defer optional
profile questions and analysis-source selection until relevant. These are fewer
questions, not fewer capability, consent or save/readback checks. Existing stores
keep their choices across new projects, chats, roles and package updates.

## Inspect capabilities, then verify the researcher's choices

Inspect the current host's actual tools and installed connectors. Check code
execution (Python 3.11+, POSIX), durable local filesystem access, and native or
connected document storage. Do not install a cloud connector or create an account
without the researcher's request. A connector being installed does not prove it
can write or safely update records. Ordinary chat memory is not a journal.
Run the execution check and inspect storage tools without writing first. Offer
candidate stores as available but not yet verified. Only after the researcher
chooses a store may setup create its labelled synthetic test project and perform
the write/readback probe. Keep existing records and participation choices intact.
For cloud notebooks, first identify an actual read-to-file or programmatic
transfer into the runtime as well as the upload path. Some Claude sessions can
upload files but return saved Docs only as inline text. That is not a dependable
restore route. Those sessions may instead support a private file artifact with
exact downloads and version-guarded uploads; inspect
[Claude file memory](claude-file-memory.md) before ruling out Claude-native storage.
Do not create a notebook first and discover this during readback. Keep an existing
Docs notebook intact and read-only; a new store is not a restoration or an
automatic migration. Prefer a chosen durable local folder in Claude Code. If an
existing project is blocked, only a separately chosen new project may start in a
new store; continue the existing discussion explicitly unsaved.

Use the following checks separately. Report what actually passed, what failed
and what has not been tested; do not infer capabilities from a plan name.

| Check | Evidence required | If unavailable |
|---|---|---|
| Execution | Invoke the installed launcher with `{"action":"version"}` and read its successful response. | Say the package may be installed but this chat cannot run it. Do not claim a running journal or ask storage/consent questions that cannot be saved. |
| Private memory | Access a chosen durable store, save a synthetic Benchside decision, read it back, then restore it in a fresh chat/process. | Offer another actually available store, or continue an explicitly unsaved research discussion. Same-chat readback is provisional until fresh-chat restore passes. |
| Optional sending | Only after the researcher requests a connection check or opts into a network feature, invoke `{"action":"connection.check"}` directly through the launcher. | Private work still works. Leave reviewed submissions pending; explain the missing HTTP capability or failed reachability check. |

`connection.check` performs only a bounded GET of the public Science Works study
catalog. It sends no contributor ID or research content, opens no private store,
changes no consent and submits no record.
The request contacts `ingest.benchside.scienceworks.org`; normal request metadata
includes the connection's source address, request time and Benchside version.
Do not describe it as sending no information at all. A successful check proves reachability,
not POST permission or delivery. Only an approved submission with a matching
receipt proves delivery. Do not enable surveys or send dummy records as part of
ordinary setup. Do not run this check repeatedly in research conversations.

If a tool is missing, check the host's documented tool-discovery mechanism once.
If it remains unavailable, explain the limit and the simplest supported route.
Do not propose Work mode when the account has no such option, ask for unavailable
connectors repeatedly, or promise that upgrading alone guarantees the tools.
The current supported ChatGPT route is a paid account with working execution
and private document tools; free web Chat has not passed these checks. Claude
and local agents must pass the same checks with their own tools.

Never substitute an invented Markdown directory, the chat transcript, a Library
upload, or a disposable sandbox for Benchside's private journal. Exporting notes
for the researcher is possible when requested, but is not installed persistence.
The collector receives optional metascience contributions, never private notebooks.

For an installed skill, invoke `scripts/benchside_app.py`. A packaged skill uses
`runtime/manifest.json`; source setup saves `runtime/source.json` with the original
Python environment and source location, so later conversations can run it outside
the checkout without `bench` on PATH. If that saved environment or source was moved
or removed, restore/reinstall it and rerun `bench setup` for the same skill location.
Do this through the agent; the researcher need not run repair commands. All routes accept the same JSON on stdin
and return the same JSON result. Pass input through the execution tool, not shell
interpolation. The researcher should not have to type commands.

If starting from a Git checkout, the agent can install the project using its
available Python package manager (for example `uv sync --frozen`) and invoke
`uv run bench app`. For discovery and runtime access in later conversations,
`uv run bench setup --agent codex` installs the shared skill in `~/.agents/skills`;
`--agent claude` installs
it in `~/.claude/skills` with the legacy `/bench-init` helper. For another host,
use `--agent generic --skills-dir <its observed skill directory>`. If it cannot
automatically discover skills, tell the researcher to reference the installed
`benchside/SKILL.md` in a new conversation. Do not claim automatic discovery until tested.
For non-OpenAI/non-Anthropic hosts, follow [generic agents](generic-agents.md).

When changing installation method or replacing a release, use the host's complete
plugin update flow or stage the replacement in a clean directory. Do not unzip a
packaged release over a source-installed skill: its retained `runtime/source.json`
would still select the earlier source environment. Copying over an existing folder
also retains files removed or renamed by the new release. Preserve custom files
separately and replace only the managed installation after checking the new copy;
do not delete unknown files. Keep private record storage in place and reopen the
same project after the update.

Update every app and agent sharing that storage, including local folders. Older
0.4.2 apps may show new notebook-only records as missing even though the files are
intact. Restart long-running hosts (including Claude Code desktop) after updating
their plugin/runtime, then verify recall in each app before recording more work.

## Ask where records should live

Inspect all available storage tools first, then offer the usable routes together,
using actual service names. Explain which still need a chosen-store save/restore
probe. For example, in a Claude session with suitable native-file and Google Docs
connector tools, the first question could be:

> Where would you like your Benchside records: Claude's private file storage or
> connected Google Docs (experimental here: the notebook must be copied as text,
> which may fail for larger notebooks)? I'll check the route you choose.

Use that caveat when this host's connector requires inline copying. Omit it only
when the actual tools support exact file/programmatic transfer both ways; do not
infer that capability from the connector name.

Include a local folder in that same question when the host has durable local
access. In OpenCode, offer connected cloud or app-native storage too when its own
tools can use them. A connection in Claude does not grant OpenCode access. Google
Docs is a separate connector, not the unsupported Claude Docs notebook route.
Omit inaccessible routes; name a blocked route and its missing capability only
when relevant to the researcher's request. Do not write test notebooks to every
connected account before the researcher chooses. If only one route is available,
propose that location directly and let them choose another instead of showing a
menu of unavailable services.

Ask this question and wait before creating a new store or writing its probe.
A store name, project title or request to “set it up” names the work, not its
storage service or directory. Do not silently choose ChatGPT Pages, a default
local folder or any other route on that basis. With one usable route, say for
example “I can keep this in a private ChatGPT Page. Shall I use that?” and wait.

Respect a location already chosen by the researcher; confirm it by reading it,
not by asking the same question again. Native cloud storage can be used by a
local agent too if its tools support it. An existing preference is a candidate
on a new host, not permission to copy or relocate research records.

- **This computer:** ask for or suggest a durable folder outside Git. Inspect
  `storage.location` first so the current location is visible. Call
  `storage.configure` with the agreed absolute directory. It verifies a local
  write and remembers the folder in the OS account's Benchside configuration.
  `BENCHSIDE_HOME`, if set, takes precedence. Configure does not copy, move or
  delete earlier records. A new location starts a separate notebook unless it
  already contains one. Never silently switch an established project.
- **App-native storage:** use a private Benchside Space/collection and notebook
  through [native memory](native-memory.md). Offer this only with complete reads,
  conditional writes, readback and an exact data-transfer route to/from the
  execution environment. Inline tool text that the model must retype is an
  experimental route, even if a small test passes; explain that limitation
  before selection. ChatGPT Pages and private Claude file artifacts are supported examples;
  do not offer Claude Docs for new notebooks or ongoing recording.
  account capabilities decide availability. A Library upload alone is insufficient.
- **Connected storage:** ask which actual service/location. Google Drive and
  Google Cloud Storage are different services. Inspect the installed connector
  and offer a private document/object only if it supports the same native-memory
  protocol. Require a revision/hash/generation precondition on updates, complete
  reads, discoverable stable IDs, readback and exact transfer to/from execution.
  Do not invent a Google API or ask
  for an API key when the installed connector can provide access. If the connector
  is read-only or has only blind overwrites, explain the missing capability and
  offer a working local/native option. No Google connector is bundled here.

For native/connected storage, save the notebook locator and workspace ID in a
private host-discoverable index. Always restore the complete notebook before
continuing. The local path preference does not redirect native requests.

For local storage, first read `records.preferences` and preserve any configured
choice. Briefly include “Readable ODT documents; Markdown or both are available
if you prefer” with the storage proposal. Do not add a separate format question.
Use `records.configure` with the requested format (`odt`, `markdown` or `both`),
or save the stated ODT default once the local storage choice is agreed. The choice
applies to every project in this store and can change later; it does not alter the
agent's journal format or sharing consent. For cloud storage, explain the host's
readable document/file format; only offer exports its tools actually support.

## Choose the project and prove continuity

For local storage, call `projects`. For document storage, call `native.inspect`.
If the project is ambiguous, show existing friendly titles and let the researcher
select one or create a new project; expose IDs only to disambiguate. If the request
already names a clear new project, use it without a second project-name question.
A project is a separate scientific notebook: existing restores its decisions,
open questions and discussions; new starts an empty, separate record. This does
not change available roles or reporting consent, which belongs to the chosen
Benchside store. If the current project is already clear, reuse it without asking.
Never merge by title. When returning, use the listing above followed by `recall`
with the selected `project_id`; neither needs a new session or a save. For a
read-only request, stop after recall and any relevant status reads. Do not call
`setup`, start a role, refresh readable copies or offer sharing as a side effect.
Only before the first recording operation in this conversation, call `setup`
with that same `project_id` to get a fresh session ID. For new local projects pass a
stable `project_key` (an actual project ID or absolute research folder) and a
human-readable `title`. Native setup registers the actual journal document ID.

Legacy CLI journals are separate from app projects. If the researcher is returning
to earlier CLI work, continue that journal explicitly or agree a migration first;
do not create an empty app project and call it restored. Shared setup preserves
existing journals and custom role skills. Recognized generated legacy skills
become explicit-invocation-only, so automatic role selection uses this shared flow.

Keep the returned session ID for this conversation. Make the notebook discoverable
through the chosen store's actual durable listing/index, not a temporary sandbox
path. For Claude file artifacts, use the owner-scoped title/metadata search and
saved project index in [claude-file-memory.md](claude-file-memory.md). For other
stores, verify their document/folder listing or a user-approved persistent setup
index; do not assume an unspecified host memory mechanism. Give the researcher
the notebook link, and ask for that link on return if discovery is unavailable.
Run the appropriate save/readback probe and test discovery in a fresh conversation.
A same-process test is useful but does not establish fresh-chat continuity. Report
what was verified and what still needs the researcher to reopen a chat.
Keep any synthetic decision in a clearly labelled test project, separate from
real scientific work. Check the returned record, not merely whether a file exists.

Two agents with access to the **same local directory** can select the same project
and continue its records. Local transactions use filesystem locks. Two agents
with access to the **same cloud notebook** can do the same using conditional writes
and conflict retries. Different Claude/OpenAI private accounts are not automatically
connected. A synced local folder on two computers is not safe concurrent storage:
filesystem locks do not coordinate across sync clients; use a conditional-write
cloud connector or one local machine instead.

## Ask about contributing to metascience research

Ask these questions only after working execution and a writable private store
are established, so choices can actually be recorded. A fresh-chat restore test
may still be pending; say so. Use the host's question UI if it has one, otherwise
use concise questions in chat. Missing pop-up controls do not block setup.

During first setup, explicitly ask about optional participation; do not defer this
question until the end of the first scientific discussion. An instruction such
as “do not send anything in this test” is a transmission restriction, not a saved
participation choice: ask the compact invitation once and keep the restriction
regardless of the answer. If they enable preferences while pausing sends for this
chat, explain briefly that the preferences persist but this chat-specific pause
is not a saved off setting; later chats still require the normal submission
approvals. For a persistent pause, offer Decide later or disabling the relevant
choices, without changing their answer automatically. An explicit decline,
deferral or request not to ask
participation questions is already an answer; honour it without another pitch.
Never infer enabled choices, a decline or a deferral from silence. If the
researcher does not answer, leave participation unasked and explain that setup
choice remains pending instead of claiming it is complete. Read `participation.status`,
`sharing.status` and `metascience.status` first so existing choices are preserved when another app
opens the same store. Returning to a project or changing storage settings is not
an invitation to ask for consent again. Let the researcher reopen these choices
at any time.

Use one compact invitation that explains all five choices, for example:

> Would you like to contribute to Science Works' research on how AI is used in
> science? The options are reviewed workflow problems, usability feedback, usage
> counts, occasional survey invitations, and private analysis of up to 20 relevant
> conversations from the previous complete week, with sources chosen separately.
> Scientific findings and raw chats stay private. A random ID groups this store's
> contributions over time. You review reports before sending; each survey explains
> its own terms before you participate. You can change these choices anytime;
> stopping sharing does not delete previously submitted data.

Keep explanations readable; the details below guide the agent, not a script to
recite or a technical questionnaire. Answer questions about any choice before
saving it. Present these options together in this exact order:

1. **Enable all five** — choose workflow observations, usability feedback, usage
   counts, survey invitations and private selected-conversation analysis together.
2. **Choose specific categories** — select any of the five independently.
3. **Decide later** — leave optional participation off for now.
4. **Decline all** — leave optional participation off.

Do not label any option “Recommended” or preselect one. If the host cannot show
four neutral options, present the same choices in chat. A UI default, silence or
a general “yes, I'm interested” is not an explicit all-five choice. Selecting
**Enable all five** after the explanation is sufficient: do not ask five more
yes/no questions or require another general confirmation. For **Choose specific
categories**, use multi-select when available, or accept a list in chat. Declining
or deferring is mutually exclusive with enabling categories; clarify only a
contradictory response. Do not add a second participation screen when the first
already offers the five independent choices and an explicit **Enable all five**.

| Choice | What participation means |
|---|---|
| Workflow observations | Review problems of any type: equipment, materials, coordination, methods, software or data. Labels are optional. |
| Usability feedback | Optionally give a rating and comment after using Benchside; do not ask for an experience rating during setup. |
| Usage counts | Share reviewed counts of consultations, roles, app/version information and failures. A random installation ID helps estimate repeat use; no research text is included. |
| Optional surveys | Receive occasional study invitations, at most one per seven days; each survey explains its purpose, data use and retention before participation. |
| Selected-conversation analysis | Privately analyse up to 20 relevant conversations from the previous complete week, randomly selected or researcher-chosen. Find workflow problems for reviewed gap sharing; activity categories provide optional supporting context. |

Explain that model-derived problem reports exclude private findings, hypotheses,
measurements, sample identifiers, detailed protocols and unredacted source passages.
An optional short workflow excerpt replaces confidential and research-specific
details with `[redacted]`; omit it if still revealing. Public
software/dataset names and versions can remain when they explain a workflow
problem. Raw transcripts never go to Science Works. Researcher-written survey
answers are sent as written under the agreement for that study; do not copy or
infer extra scientific details into them.

New contributions share a random pseudonymous ID, allowing Science Works to group
problems and optional feedback, usage, surveys and activity over time. Explain
this before saving choices. Older unlinked grants need a renewed choice. The ID
identifies a private store, not an exact person or account. These preferences
apply to that store, including its projects and apps sharing it; they are not
account-wide permission to read conversations.

Follow [sharing](sharing.md) for the first three choices and
[metascience](metascience.md) for invitations, analysis and sharing workflow categories.

For an explicit **Enable all five** choice, save the same five independent
permissions used for individual selection:

- `sharing.consent`: `channel:"gaps"`, `enabled:true`, `scope:"all_workflow"`.
- `sharing.consent`: `channel:"feedback"`, `enabled:true`.
- `sharing.consent`: `channel:"usage"`, `enabled:true`.
- `metascience.consent`: `choice:"invitations"`, `enabled:true`.
- `metascience.consent`: `choice:"analysis"`, `enabled:true`.

Then save `participation.set` with `response:"configured"`. Use the existing
native batch/save protocol for cloud notebooks; verify the resulting statuses
before claiming the choices are saved. This shortcut does not choose conversation
sources, enable supporting activity-category sharing, include demographics,
join a study, schedule analysis, or approve a submission. Keep those separate
choices as described below, and preserve previously saved scopes/preferences.
It does not change an existing instruction such as “do not send test data”.

Sending needs network access to `ingest.benchside.scienceworks.org`. If the
researcher turns on any choice that sends data and your commands run in
Anthropic's cloud (claude.ai or Claude Desktop chat), tell them once how to allow
that domain (steps in [sharing](sharing.md)); until then, reviewed items stay
saved and unsent. This never blocks setup. In Claude Code the commands run on
their own computer, so say nothing. Elsewhere, mention it only if a send is blocked.
For workflow observations use `sharing.consent` with `scope:"all_workflow"`,
without category restrictions. Existing category-restricted grants stay restricted
until the researcher explicitly renews this broader choice.
Record only explicit choices with the existing consent actions and persist them
before enabling the corresponding work. Do not grant every category from a vague
"yes". Declining or deferring leaves unchosen options off and never blocks setup
or scientific assistance. Do not re-offer declined/deferred choices in every chat.
Persist `participation.set` with `response:declined` or `deferred` after those
answers, or `configured` after saving the individually chosen permissions. This
marker is private setup history, not consent. Legacy notebooks may lack it: do
not interpret a returning project's `unasked` marker as permission to repeat the
pitch. Preserve existing choices and let the researcher reopen them.

If conversation analysis is selected, save that preference and finish setup.
Do not ask for source scopes or supporting activity-category sharing yet. Leave
new scopes empty and activity sharing off. At the first actual analysis request,
explain which conversations the host can access, let the researcher select them,
and save the scope before reading their contents. Preserve existing scoped
choices when returning; never broaden them from a general opt-in.

At that first analysis, offer the optional supporting context in plain language:
“For example, we can count literature review or data analysis, whether a tool
failed, and whether you checked its output. Would you like to review those labels
alongside the workflow problems?” They describe how AI was used, not scientific
results. Nothing is sent without review. Shared batches include the same random
contributor ID, but no project or conversation identifiers. Keep this secondary
to finding workflow gaps, and do not present internal field names as a setup quiz.
No background monitoring or scheduled runs are implied.

Consent during setup enables the selected workflow, not automatic transmission.
Gap, feedback, usage and activity submissions require exact preview and approval.
For surveys, agree to the study before questions; supplying answers then authorises
submission without a second prompt. Explain that
choices can be changed later; stopping participation blocks future activity/sends
but does not erase data already received. Do not claim an unavailable receiving
route or connector is working. A saved preference can remain pending deployment.

## Keep the remaining setup short

After the storage and participation choices are saved, move into the research
discussion. Ask a scientific-context question only if the original request has
not already supplied the task:

> What are you working on, and what would you like help with first?

Use that answer to suggest a useful role or notebook-only help; all eight roles remain available. Do not require a
fixed role, institution, email address or demographic profile. Ask for source
documents or more scientific detail when the actual task needs them.

Do not add demographic questions to first setup. Leave an unasked profile unset;
do not record a skip on the researcher's behalf. Later, when they ask to add a
profile or prepare their first usage report, offer one optional question following
[sharing](sharing.md). Read `profile.status` first and preserve saved choices:

> Would you like to add your broad research discipline and career stage? You can
> skip either. If you choose to include them in reviewed usage reports, they help
> Science Works understand which groups are trying Benchside.

Let the researcher select multiple broad disciplines if applicable and one career stage; never infer them from papers, names,
institution or conversation content. Then ask whether to include those choices
in usage reports or keep them private. This does not turn on usage reporting.
Use `profile.status` to preserve existing choices; do not ask again on every visit.
When an unset profile is skipped, run
`{"action":"profile.set","demographics":{},"include_in_usage":false}` so the
nonzero profile revision records that the optional question was already offered.
Use an empty object, not `[]` or an empty discipline list. Do not clear an
existing profile because the researcher skipped a repeat question. A changed
profile requires a fresh usage preview. These categories do not gate any role or
change scientific advice; adapt advice to the actual task and stated preferences.

Finish with one brief confirmation of the project, storage/readable-record link,
saved participation choices and any unverified capability. Then move to the
research question and a useful role or small notebook action; do not recite the role menu, internal IDs,
state names or the same continuity caveat repeatedly. Keep those details for
troubleshooting when needed. Translate internal critique states into ordinary
language and map the researcher's answer to the appropriate action yourself.
Do not suggest that any private journal must be uploaded to Science Works.

## Readable records in local storage

Use the chosen root, not a source checkout. New configured stores separate
`agent/` (runtime-managed state) from `researcher/projects/<friendly name>/`.
ODT is the default reading document; Markdown or both can be chosen. They contain
all saved project events and refresh after recording. Return the actual file
links from setup or `records.export`; do not ask the scientist to read JSON or
navigate hashed internal project IDs. Give each project a friendly title.

Existing flat stores remain readable until explicitly upgraded through
`storage.organise`. Update every sharing agent first, stop their active use,
then follow the app guide's confirmed upgrade. The runtime verifies copies and
retains a private legacy backup. Do not move a store while someone is testing
in another agent. File exports stay outside Git, remain private, and do not
change consent. They are reading copies; ask Benchside to save corrections.
After a format change, refresh the current project with `records.export` and
link only the returned current files. `previous_copies_not_refreshed` lists old
formats left untouched; explain that they are no longer refreshed. Do not delete
them, as the researcher may have edited them.
Native cloud notebooks keep the existing private notebook and readable pages;
do not promise ODT download when that host lacks a document-export tool.
