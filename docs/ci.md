# CI/CD integration

Last updated: 2026-12-05

## Two different lanes

This repository's active CI runs Flywheel's own implementation tests and repository checks. It does not run consumer-product journeys, authenticate independent actor receipts, provide Apple/GPU machines, configure branch protection, or deploy anything. The [consumer workflow example](../templates/verification.yml.example) is intentionally not active until the project supplies its real runner recipes and trusted reporters.

## Consumer evaluation sequence

1. A protected acceptance process pins the complete feature/learned-check inventories, scenario plan, final source/build identity and runner capabilities. Independent review must assess completeness and changed gates. Do not let a candidate silently remove its failing features.
2. Build the actual development artifact and launch dependencies on qualified hosts. Dispatch **the full required inventory** to non-author peer and cross-harness contexts. A change-scoped smoke suite is feedback only. Use isolated resources or serialize.
3. Run every required browser/mobile/simulation/CLI/API lane on capable machines. Preserve actual native counts, side effects, recordings, sensitivity and cleanup. Missing remote capability is an explicit failed/blocked required lane, not a skipped green job.
4. A trusted reporter collects authenticated executor receipts and artifacts. Materialize approved remote artifacts inside the dossier for v1 local hash validation. Bind results to the final candidate/plan/recipes/environment. Preserve all attempts and use a new run ID after any correction.
5. Obtain substantive qualified non-author outside review and a distinct final verification verdict. One qualified non-author may perform both. Every required scenario still needs its independent same-harness/cross-harness execution evidence.
6. Run the reviewed/pinned Flywheel gate and native project checks. Configure a **required aggregate** that fails on any required failure, missing job, cancellation, skip, zero-run outcome, stale receipt, unresolved finding or missing review. Do not treat GitHub's native `skipped`/`neutral` labels as product passes.
7. Only after all required scenarios pass, request protected human approval for the exact artifact, environment and one-way actions. Keep production credentials in a separate trusted deployment job. Read back the deployed artifact and run authorized production-safe observations after rollout.

## Practical controls

- For matrix jobs use `fail-fast: false` to preserve independent failures. Retain artifacts with `if: always()` and fail uploads when required evidence is absent. Artifact-upload success is not scenario success.
- Explicitly inspect every required job's conclusion in the aggregate, including jobs skipped by dependencies. Do not use `continue-on-error`, empty matrices, focused tests or `|| true` to manufacture green.
- Authenticate the executor and human through the platform or trusted reporter. Never accept an arbitrary PR-written approval JSON as authority. Require code-owner review for gate, workflow, inventory, plan and acceptance changes.
- Pin the gate implementation/workflow to a reviewed protected revision; a PR cannot be its own unreviewed enforcement root. Pin dependencies/actions according to project policy and update them through reviewed changes.
- Keep secrets away from untrusted PR code. Do not run untrusted changes with privileged `pull_request_target` credentials. Fork evaluation and private evidence need an approved runner/access design.
- Set realistic time/spend/retry limits. Flaky checks keep their failure history; diagnose and qualify fixes, not rerun-until-green. Unknown runner/approval/retention configuration stays an adoption gap.

This guide specifies integration obligations. It does not claim repository settings, protected environments, self-hosted runners or external accounts were configured by writing documentation.
