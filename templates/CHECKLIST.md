# Required verification checklist

Last updated: 2026-12-05

Starter checklist, **not an executed test result**. Map every ID to an executable required scenario in the accepted plan. Add a `LEARN-...` entry for every verification finding or human correction, with a real guard/test, CI job and known-bad rejection proof. Do not silently remove failing rows.

- [ ] CHECK-REAL-BOUNDARY: Drive the real development user/caller path and independently read back its effects.
- [ ] CHECK-INDEPENDENCE: Non-author peer and cross-harness runs, outside review and distinct final verification.
- [ ] CHECK-FRESH-EVIDENCE: Final candidate/plan/recipe/environment match, nonzero native checks, recordings, retained effects and cleanup.
- [ ] CHECK-ONE-WAY: Sandbox one-way workflows before separate exact-artifact human production approval.

Learned checks: none captured in this starter. Discovery is not closed until an executable check and sensitivity evidence are added.
