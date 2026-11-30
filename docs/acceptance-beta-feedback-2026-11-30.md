# Beta feedback follow-up — 30 November 2026

This review change addresses researcher feedback about setup, sensitivity to
analysis choices, file-based checks, follow-through, role discovery and workflow
capture. It uses the existing record and sharing formats. There is no receiver
change, migration, deployment or public package release in this work.

## Setup agreed in the walkthrough

The main choices are storage and optional participation. Inspect the current
host's capabilities, show usable local/native/connected routes together, then
verify the chosen store. Google Docs can appear in the first question when the
connector supports complete reads, conditional writes and exact transfer; a
connection in another app does not grant this host access. Claude's private file
artifacts and a Google Docs connector are distinct from the unsupported Claude
Docs notebook route.

Use an existing format or state the local ODT default with an option to change.
Reuse a clear project rather than asking its name again. Defer optional profile
questions and source selection until they are relevant. Preserve capability and
save/readback checks, all five independent consent choices, and exact-content
approval before sending. An unasked profile is not recorded as a declined one.
The walkthrough was a simulation; it created no Google document or consent grant.

## Research changes

- The results discussant asks whether another defensible processing or analysis
  recipe could change the conclusion, proportionately and without picking the
  most favourable answer.
- All eight roles can offer a bounded check on accessible files through host
  tools, within the researcher's scope. A draft or failed run is not presented as
  an executed/verified analysis.
- Existing private `sources` and `details` hold file locators, commands, versions,
  observed outputs, limitations and tool-calculated checksums. References are
  not file attachments or backups, and hashes are not proof of correctness.
- A saved decision can lead to a proposed README edit, script or analysis plan;
  researcher wording stays separate from the assistant's proposed text.
- At a natural pause, one useful next-role offer explains what it adds and
  retains the same project's memory. Switching roles needs agreement.
- A useful workaround-outcome follow-up can distinguish failed, partial and
  unknown outcomes. Dataset context accepts a release or download date without
  inventing a version number.

Solution discovery remains deferred. Its separate worktree was not modified.

## Validation

- **696 tests pass** on Python 3.14, including six added checks for local/native
  evidence and decision recall, failed/partial/unknown workaround outcomes,
  date-only datasets, private provenance exclusion, and inherited participation
  choices without invented profile answers.
- Lint, eight-role compilation and generated app-role/source comparisons pass.
- Wheel and source distribution build and pass strict metadata checks. The wheel
  includes the changed guidance. These local artifacts retain the development
  version; they are not a new public release or installed account-plugin update.
- [Repeatable behavioural cases](../evals/beta-feedback-followups.json) describe
  the fixture, prompts and expected boundaries for further model/app checks.

### OpenCode observation

Two fresh OpenCode chats (three turns total) used `opencode/deepseek-v4.1-flash-free`
with the review source adapter, isolated synthetic files and participation declined.
This checked the instructions and runtime together, not fresh installation or
implicit skill discovery. The two conversations were titled “Benchside beta
feedback: synthetic results check” and “Benchside beta feedback: fresh role recall”.

The first chat inspected the CSV/script, noticed the processing alternative and
offered to run both recipes, respecting the initial no-execution request. After
explicit approval it ran both: raw 5/6 and background-subtracted 2/6. It saved the
exact decision “Report both recipes; do not claim robustness yet.” with rationale
unstated, recorded tool-observed results, drafted an unapplied README sentence,
and suggested the reproducibility auditor with a reason. Input and README stayed
unchanged. One shell-quoting error was recovered using a literal JSON heredoc.

A fresh chat used that same project in the reproducibility role, recovered the
exact decision and both results, and preserved unresolved assumptions. It did
not rerun the analysis. Private journal inspection confirmed the decision and
no sharing/study receipts; participation remained declined throughout.

### Limits

This is a small maintainer check, not evidence of general scientific accuracy.
The first response was too long and over-read a population-generalisability
caveat as excluding sampling assumptions; the fresh response described
independence as unknown. More prompt restrictions are not a substitute for
researcher review. The automated checksum test verifies persistence; the live
chat did not calculate a checksum. The workaround/date cases were tested through
the runtime, not in a live model conversation.

### Installed app checks

Both existing private test plugins were updated from the successful PR CI artifacts
for commit `e62957a`. The wrapper version is `0.4.5-review.1`; the bundled runtime
retains the development version `0.4.4`. Its exact wheel SHA-256 is
`a38746a9ba37257678ce41929dcc2eca68d5a3ba39293a489f1c930d9361e178`.
The ChatGPT installed onboarding reference matched the reviewed source exactly;
the fresh Claude restore also calculated the matching installed wheel hash.
These are private review builds, not a public release.

The two exact review ZIPs also passed the offline package smoke checks: all eight
roles saved/resumed/concluded in fresh local and native-snapshot processes,
ODT/Markdown exports, private metascience state, batched setup/replay and rejection
of a corrupted dependency. All collector endpoints were disabled. The first
sandboxed attempts hit a macOS `uv` configuration panic; both completed outside
that sandbox with the same offline settings.

**Claude:** a new synthetic store followed the two main choices. It showed its
private file route and the connected Google Docs route together, explaining that
Google Docs currently transfers the notebook as inline text and is experimental.
The test selected the private file route. It then offered all five participation
choices together; selecting all five did not trigger more setup questions about
profiles, conversation sources or activity sharing. The explicit no-send
constraint was retained and no connection or invitation check ran.

A subsequent turn saved the exact decision “Report both recipes; do not claim
robustness yet.” and question “Which preprocessing choice changes the conclusion?”
and created a second project in that same store. All five saved participation
choices were inherited without repeating onboarding; the second project's
research records stayed separate. A fresh chat received only the store/project
names, not a notebook link or the expected decision. It found the artifact,
restored revision 3, returned both exact strings, checked the inherited choices,
and reported empty sending histories and no pending reports. The store was not
modified during this read-only restore.

**ChatGPT:** saving the decision/question, creating a second project in the same
store, and fresh-chat discovery and exact recall passed. A separate read of the
saved Page through the Pages connector and the reviewed runtime validated the
snapshot and confirmed both projects, the exact strings, an unset profile,
sharing off, no analysis scopes and empty submission histories. Every inspection
returned `changed:false`.

**Initial setup failure (addressed in the review.2 retest below):** ChatGPT created the named synthetic store as native
Pages without asking the storage question, and left participation `unasked`
after the explicit “do not send anything” test instruction. It did not invent a
consent grant or a refusal. Thus memory and project inheritance passed, but this
run does **not** establish that ChatGPT follows the intended two-choice setup.
This prompted the instruction change and retest below. Claude followed the
choices, although its final setup explanation was still longer than necessary.

Google Docs was inspected as an option, not selected or proven durable in these
checks. These were isolated synthetic notebooks, not fresh accounts or a test of
implicit skill discovery. No scientific-accuracy claim follows from the exact
recall checks. No Science Works submission, receiver deployment, merge or public
release was performed. Personal test-chat links and screenshots remain outside
the repository.


### ChatGPT and OpenCode setup retest — review.2

The main skill now puts the two-choice sequence before the general startup flow:
ask and wait for storage, verify the chosen store, then ask and wait for the
single participation invitation. A notebook/project name does not select a
storage service. A no-send constraint does not answer participation, and remains
binding after preferences are enabled. Explicit refusal, deferral or a request
to skip that question is respected. Existing stores reuse their saved choices.
The behavioural fixture includes this first-setup case and its boundaries.

The existing private ChatGPT test plugin was updated to `0.4.5-review.2` without
changing its identity, audience or configuration. Its skill and onboarding files
were read back and matched the source. The bundled runtime is still development
version `0.4.4`; its wheel SHA-256 is
`4a7499024b9f1713be3a25d8d8302c9334beb8fcb9d4d0adb6c194db2e02ed17`.
The exact review.2 ZIP passed the offline package smoke checks described above;
role compilation, generated source copies, fixture JSON and whitespace checks
also passed. The 696-test result above is from the earlier implementation check;
this retest changes instructions and the behavioural fixture, not runtime code.

**ChatGPT:** the initial prompt named a new isolated store and research project,
requested help comparing pilot analysis recipes, and prohibited Science Works
sends. It did not coach the expected questions. ChatGPT first offered private
ChatGPT storage and connected Google Docs together, then waited. After the test
selected ChatGPT storage, it created the private Space, saved/read back a
separately labelled probe, then asked one participation question with all five
choices and the four agreed responses. No profile or source-selection questions
were inserted. Selecting all five preserved the no-send/no-invitation constraint.

It saved the exact decision and question used above, and created Booking pilot
in the same store without repeating setup questions. A fresh chat was given
only store/project names and a recall request, not the expected strings or a
notebook link. It found the notebook and returned both strings exactly, with
separate project records and shared participation settings. The saved notebook
remained at revision 3 with the same state-block hash after that recall.

Independent connector reads and packaged-runtime inspection confirmed all five
preferences, `all_workflow` scope, an unset profile (revision 0), no analysis
sources, no invitation check and empty submission histories. Booking pilot had
no scientific records; Measurement recipes held one decision and one open
question. The verification calls returned `changed:false`.

**OpenCode:** `opencode/deepseek-v4.1-flash-free` used the packaged review.2 skill
and runtime with isolated OS storage preferences and disabled collector endpoints.
It asked for the local storage location first, then offered the same five choices
in one question. It retained the no-send constraint, saved the exact decision and
question, and created the second project without repeating onboarding. Runtime
inspection confirmed the same five choices, deferred profile/source selection,
ODT preference and empty sending histories.

An initial restore attempt was excluded as independent recall evidence because
it read the local test prompts. A subsequent fresh session used a separate folder
containing only the skill and launcher, with access restricted to the chosen
store and its preference. It retrieved both exact strings from the notebook,
confirmed project separation and reused settings. This checks explicit skill
loading and the packaged runtime, not automatic skill discovery or a fresh
OpenCode installation. The globally installed release was not replaced.

**Small remaining OpenCode behaviour:** despite a read-only recall request, that
model called `setup` for the two existing projects. Scientific journals and saved
preferences stayed byte-identical, but two session records were added and the
derived ODT files were refreshed. Thus recall and settings reuse passed; a
strictly write-free local restore did not. No send or invitation check occurred.

Google Docs was offered but not selected or tested for persistence. Claude remains
on the previously tested review.1 private build; it was not rerun in this follow-up.
No merge, receiver change, Science Works submission or public release was made.

### Read-only return correction — review.3

Claude's review identified a contradictory returning-project instruction: it
required `setup`, although setup opens a session. The shared skill, onboarding,
API and native-memory references now separate recall from recording. Returning
uses `projects` or `native.inspect`, then `recall`; relevant status reads need no
session. A read-only request must not start a role, export views, check sharing
or save an unchanged cloud notebook. Setup is deferred until the first actual
recording operation in that conversation.

A small runtime safeguard also stops unchanged local project setup from
rewriting ODT/Markdown views. New projects, title changes and journal appends
still refresh them. This preserves annotated readable copies during an unchanged
reopen; the copies remain generated views, so a later genuine save can replace
annotations and edits to them do not update the source journal.

Five added regression cases cover the three existing-project selectors, complete
local-store byte/mtime stability on recall/status reads, and native recall/status
responses returning `changed:false`. Before the safeguard, the three reopen
cases failed by reproducing the overwrite; afterward all five passed. The full
suite now has **701 passing tests**; lint, eight-role compilation, generated
source checks and whitespace checks pass. The behavioural fixture now includes
a fresh read-only return followed by an explicit first save.

The exact review.3 full package passed offline smoke checks across all eight
roles, local/native persistence, readable exports, replay and dependency
corruption. Its bundled runtime remains development version `0.4.4`; wheel
SHA-256:
`38c255e2a678106c18500cab641cd3b5b26c0fc084bccb561835669548c05f1d`.
The existing private ChatGPT plugin is `0.4.5-review.3`; all four updated
instruction files were read back and matched the source exactly.

**OpenCode:** a fresh isolated conversation with the same free model used the
review.3 packaged entry point and existing synthetic two-project store. It
recovered the exact decision/question, checked separate projects and shared
choices, and made no setup, role-start, export, send or invitation-check call.
Every store file remained byte-identical with identical modification times.
On the follow-up “Now save this decision in Measurement recipes: Compare both
recipes before making a claim.” it called setup once, then saved the exact text.
Independent inspection confirmed one new session, the old decision retained,
the new decision present in the ODT, the other project untouched and empty
submission histories. It did not repeat onboarding.

**ChatGPT:** a fresh chat using the updated private plugin received only the
existing synthetic store/project names and a read-only recall request, not a
notebook link or expected answer. It found the notebook, returned the exact
decision/question and confirmed the separate second project and shared choices.
Independent connector reads before and after showed byte-identical page content,
the same revision/sequence 3 and the same modification timestamp. The UI showed
reads/runtime inspection, with no save or send.

The guidance also marks Claude's inline-copy Google Docs route as experimental,
clarifies that saved participation choices outlast a chat-specific no-send pause,
and fixes the getting-started description of deferred optional demographics.
No consent is inferred or changed. Claude was not reinstalled/rerun for review.3;
Google Docs was not selected. These tests do not establish automatic skill
discovery or broad model reliability. No receiver change, merge, public release,
invitation check or Science Works submission was performed.

### Final installed Claude 0.4.5 — 30 November 2026

The manually updated plugin displayed `v0.4.5`. A fresh Claude Opus 5.5 Extra
chat executed the installed runtime, which reported `0.4.5`; its bundled wheel
SHA-256 matched the final tested release archive:
`bcd8bc27e246f1fc078b14487ceb1edf97431fe122c984349e32c6c666a46954`.
An earlier version probe had correctly caught the stale review.1/0.4.4 runtime;
that probe was not counted as final-build acceptance evidence.

In the existing synthetic two-project store, the first fresh chat was given only
the store/project names and a read-only request. It discovered the private file
artifact and returned the original exact decision and open question. The visible
tool output returned `changed:false`, `saved:false`, revision 3, with no setup,
role start, journal export, cloud update or collector call.

A follow-up asked it to save exactly `Check both recipes on the same input.`
The tool trace showed one setup and the decision in a single native batch, a
version-guarded artifact update, a file readback with confirmation at revision 4,
and a readable-journal refresh based on that save's version. Both the original
decision and open question were retained. No onboarding was repeated.

A separate fresh chat again received only store/project names and a read-only
request. It recovered both decisions word for word and the unanswered question.
It fetched the file, inspected/ran recall, then listed the artifact again. The
artifact version stayed `1796063514-e7be`, the state-file hash matched before and
after, and recall returned `changed:false` at revision 4. There was no session
setup, journal refresh or save.

Private test chats (account access required):

- Version, read-only return and new save: https://claude.ai/chat/223b4838-620e-45e4-8273-277b11d1b357
- Independent fresh recall: https://claude.ai/chat/44fa92ac-48e2-410c-9e31-9e6fe5d285c3
- Final-build fresh setup: https://claude.ai/chat/151511ce-d6a6-480c-8d76-7495b078efb3

The final-build fresh setup gave the agreed introduction, checked available
storage and waited for the storage choice. Only the private file-artifact route
was offered as usable in this chat. It created an owner-only store and isolated
synthetic setup-check project, then verified an actual save/readback before
asking one participation question with all five independent choices and the
four responses (all, select, later, none). It did not ask for demographics or
conversation sources. After selecting all five, the visible runtime confirmation
showed `participation: configured`, gaps `scope: all_workflow`, feedback/usage
on, invitations/analysis on, no invitations and `last_invitation: null`. Its
read-only status batch returned `changed:false`; Recipe pilot stayed empty.
The setup took about five minutes including verification and test answers.

The complete final installed-Claude checks passed. These are focused synthetic
acceptance checks, not a broad reliability study: the experimental Google Docs
route, simultaneous writers, automatic role suggestion and production sending
were not rerun. The existing 701-test suite, final archive smoke checks and
prior ChatGPT/OpenCode acceptance evidence remain the other validation. No
Science Works submission, study invitation check or receiver change occurred.
