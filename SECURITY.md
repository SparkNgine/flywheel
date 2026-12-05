# Security

Last updated: 2026-12-05

Flywheel is an engineering policy and local metadata validator, **not a sandbox, identity provider, signature verifier, deployment authorization service, or robotics safety certification**. The [evidence trust model](docs/evidence.md) documents those boundaries.

Report suspected vulnerabilities through the repository's private security reporting channel if available. Do not publish secrets or exploit details in an issue. No private reporting endpoint or response SLA is claimed until maintainers configure one. Ordinary gate correctness reports can be public when sanitized and non-sensitive.

The scripts use repository-local paths and reject traversal/escaping symlinks. They still consume files from a checkout controlled by its writers; concurrent hostile filesystem changes and fabricated records are outside the local trust boundary. Run only on approved checkouts with trusted reporters. Recorded command output can contain secrets. Inspect evidence before publication.
