# Collector address change for the next release

The default collector changes to `https://ingest.benchside.scienceworks.org`.
For `bench share send`, workflow contributions go directly to
`https://ingest.benchside.scienceworks.org/v1/gaps`.

Ben confirmed on 3 December 2026 that the old and new hostnames serve the same
Worker and storage, with no redirect and no shutdown deadline for the old name.
This client change does not change report schemas, route paths, limits, consent
or SHA-256 receipt verification. In particular, it does not downgrade current
reports to the older `benchside.gaps.v1` format mentioned in the migration note.

The shared collector setting also supplies `/v1/feedback`, `/v1/usage`,
`/v1/surveys`, `/v1/activity` and `/v1/studies`. All use the new hostname by default;
existing `BENCHSIDE_<CHANNEL>_ENDPOINT` overrides remain unchanged. The explicit
`connection.check` diagnostic continues to check the official study catalog.

## Existing installations and pending reports

- Published packages keep their original default until the researcher updates.
  They continue to work through the old hostname, according to Ben's notice.
- Existing private notebooks, saved participation choices and receipts stay intact.
  Updating does not require onboarding again.
- An old pending draft retains the destination the researcher reviewed. An update
  must not silently send it to a different destination, even when both addresses
  belong to Science Works. List it with `bench share drafts`; with the researcher's
  agreement, prepare a replacement using `bench share preview --replace-draft <id>`
  (and the original channel/options), display its complete payload and new
  destination, and obtain approval before sending. App agents use the equivalent
  `sharing.drafts` and `sharing.preview` actions.
- An explicit override to the old endpoint still works. Do not rewrite user
  configuration automatically or rely on HTTP redirects.
- A survey accepted for the old destination must be reviewed and accepted again
  for the new one. Do not migrate its stored participation acceptance silently.
- In hosts with restricted network access, the researcher may need to allow
  `ingest.benchside.scienceworks.org`. Keep the old domain allowed if they still
  use older packages. Do not broaden network settings without their permission.

## Validation and release

Use local receivers or stubbed transports for synthetic tests. Do not submit
anonymous test records to either production hostname: these share real storage.
The regression tests cover default destinations, retained explicit overrides,
direct requests, approval bound to a destination and matching SHA-256 receipts.
Existing transport tests cover refused redirects and invalid receipts.

Before publishing, assign the next release version, build the Python and all app
packages from the same reviewed commit and include the hostname/allowlist change
in the release notes. Update
directory-submission candidates to that release; the earlier review archives
remain snapshots. Tell Ben the version only after it has actually been published.
No receiver deployment or data migration is needed for this client-only change.
