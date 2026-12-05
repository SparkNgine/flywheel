# Flywheel feature inventory

Last updated: 2026-12-05

Complete initial repository scope, not an execution result. Every row maps to the complete Flywheel verification recipe. Native CLI entry points and non-runtime document/skill surfaces are explicit. Flywheel does not ship a web/mobile/robotics application or those platform drivers.

- [ ] FEAT-POLICY: Copy a single self-contained repository-neutral five-step engineering contract; load through native instructions. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-SKILL: Give a non-author verifier the combined portable skill and work packet; it must drive real workflows, return defects, retain evidence and refuse self-certification. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-INIT: `init --repo` copies four starter files into an existing repo, preserves unrelated content and refuses collisions without partial file writes. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-SNAPSHOT: `snapshot --repo` reports HEAD and deterministic nonignored source content identity, including additions/deletions/mode, while excluding separately hashed change dossiers. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-GATE: `gate` validates complete inventories, independent two-harness observations, fresh evidence/review/final verdict and separate production-approval bindings; malformed/missing records fail closed. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-RECORDING: `record_terminal.py` captures actual noninteractive CLI output in an asciicast recording, preserves nonzero process exits and refuses recording overwrite. [Recipe](features/complete-flywheel.md).
- [ ] FEAT-ADOPTION: Templates, domain adapters, CI/trust guidance and pinned inert upstream snapshots enable project-specific adoption without hidden global installation or false runtime claims. [Recipe](features/complete-flywheel.md).

CLI help/version and malformed-input paths are subfeatures of the corresponding command workflows. Source integrity is part of adoption and quality checks. Current pass/fail results belong in each candidate's receipt, not these boxes.
