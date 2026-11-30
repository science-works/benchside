# Beta feedback follow-up — 30 November 2026

This review change addresses researcher feedback about setup, sensitivity to
analysis choices, file-based checks, follow-through, role discovery and workflow
capture. It uses the existing record and sharing formats. There is no receiver
change, migration, deployment or published package in this work.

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

Claude/ChatGPT account plugins, real Google Docs storage and the new setup flow
in a fresh installed app have not been retested here. Existing storage/concurrency
protections remain in place. Before publishing, review this change and exercise
the shorter setup in the intended host; a model may still ask unnecessary questions.
