# Benchside 0.4.6

This release updates the default Science Works collector to
`https://ingest.benchside.scienceworks.org`. Workflow contributions now go directly
to `https://ingest.benchside.scienceworks.org/v1/gaps`; feedback, usage, surveys,
activity and the study catalog use the same new hostname.

The old `ingest.benchside.science.works` address remains supported by the same
Worker and storage, according to the operator's migration notice. Older installs
can continue working. This release does not change submission formats, private
record storage, participation choices or receipt verification. Explicit endpoint
settings are preserved, and redirects are still refused.

## Update

For a local installation, use `uv tool upgrade benchside` or
`python -m pip install --upgrade benchside` in the existing environment, then
rerun the same `bench setup` command to refresh the installed skill. Keep your
existing record location and reopen the project; onboarding does not restart.

For a hosted app, update the existing plugin and start a fresh chat:

- Claude plugin: `benchside-claude-plugin-0.4.6.zip`.
- Claude standalone skill: `benchside-claude-0.4.6.zip`.
- OpenAI/portable plugin: `benchside-plugin-0.4.6.zip`.

**Claude network access:** add `ingest.benchside.scienceworks.org` to Additional
allowed domains if your account restricts network egress. Keep the old domain
allowed while using older packages. A package update cannot change this account
setting for you.

**Pending contributions:** a draft reviewed for the old address cannot silently
be sent to the new one. Review and agree to replace it, check the payload and new
destination, then approve the new preview before sending. Surveys accepted for
the old destination also need renewed acceptance for the new one. See the
[migration notes](collector-domain-migration.md).

## Validation

The endpoint change passed 716 local tests, including 15 migration regression
cases, with synthetic sends handled by stubs or local receivers. Independent
review also exercised redirects, invalid receipts and pending-draft replacement
against local servers. The endpoint PR passed CI on Python 3.11 and 3.14.

Release checks build and exercise the Python distributions and all three plugin
archives. No production submissions are needed to validate this migration. Live
DNS/Cloudflare behaviour and installed hosted apps were not retested for this
release; the instructions identify the new network allowlist requirement.

The updated demo guide uses isolated test storage or stops at a sharing preview.
No receiver deployment or storage migration is part of this release. Public
plugin directory submission remains separate from downloadable packages.
