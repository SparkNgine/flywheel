# Contributing

Last updated: 2026-12-05

Read [AGENTS.md](AGENTS.md), the [portable contract](ENGINEERING_OVERLORD.md), and [engineering standard](docs/engineering-standard.md). Use small checkable changes and preserve public interfaces, evidence and licenses. Discuss changed acceptance, weakened gates or new dependencies explicitly.

Run `python3 scripts/run_checks.py` and `python3 scripts/check_repository.py`. Exercise actual changed CLI workflows with the [verification recipe](docs/testing/verification.md). New decisive checks need demonstrated intended-failure rejection. Unit tests alone do not satisfy independent verification.

Use `YYYYMMDD.xx` work branches/PR titles/releases; reserve the identifier in the yearly index and keep review/evidence under its dossier. Every PR needs non-author outside review and independent final verification, with same-harness/cross-harness execution obligations. Keep missing capabilities blocked. Never publish credentials, personal paths, private project information or private agent names. Source snapshots retain original notices and are never active runtime instructions.

Do not push, merge, release or deploy without the applicable authority. Contributions to this MIT project must be yours to contribute and must preserve third-party license obligations. See [provenance](docs/provenance.md) before changing vendored sources.
