# Flywheel

Last updated: 2026-12-05

**An engineering stack that turns building, independent verification, and feedback into a repeatable loop.**

Flywheel is repository-neutral and coding-harness-neutral. Its portable contract works for web, mobile, robotics, services, CLIs, libraries, and documentation. Each project supplies its real launch commands, qualified drivers, fixtures and acceptance predicates.

## Start with one file

Copy **[ENGINEERING_OVERLORD.md](ENGINEERING_OVERLORD.md)** into a repository. Load it explicitly from `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, or the target harness's documented instruction mechanism. It contains the full policy, domain guidance, evidence contract and adoption checklist without depending on this repository.

Copying instructions is the beginning, not automated enforcement.

## The five steps

1. **Prove what is done.** A non-builder launches the real development environment, exercises the actual user/caller boundary, observes effects, and supplies screenshots/video or an actual terminal recording.
2. **Test it like a human.** Maintain a concise complete product feature map and learned-check checklist. Every production-candidate CI/CD evaluation covers the entire required inventory, including existing features.
3. **Challenge independently.** Require separate same-harness and cross-harness verification. Claude-built code needs an independent Claude verifier and Codex verifier. Return bugs to the builder, then reverify the corrected candidate.
4. **Protect one-way doors.** Verify destructive/external workflows in development first. Use Stripe sandbox, mail sinks and private previews. A human separately approves the exact production artifact, environment and actions.
5. **Make learning executable.** Every verification discovery or human correction becomes a demonstrated failing check, listed in the required inventory and run by CI. More instructions alone do not close a defect.

## Included

- [Portable engineering contract](ENGINEERING_OVERLORD.md).
- [Combined independent-verification skill](skills/flywheel-verify/SKILL.md).
- A Python 3.11+ standard-library [initializer, content snapshotter and metadata gate](scripts/flywheel.py).
- [Feature/checklist/plan/receipt/work-packet templates](templates/README.md), [domain adapters](docs/adapters.md), [CI integration](docs/ci.md), and [evidence/trust model](docs/evidence.md).
- [Pinned compatible upstream verification source snapshots](third_party/README.md), original licenses, hashes and [methodology provenance](docs/provenance.md).
- Executable adversarial gate tests and real CLI verification procedures. No global installer, hosted service, production deployer or bundled browser/mobile/robotics runtime.

## Quick start

From a Flywheel checkout:

```sh
python3 scripts/flywheel.py --help
python3 scripts/flywheel.py init --repo /path/to/existing-repository
```

`init` copies four files: the portable contract, starter `FEATURES.md`, starter `CHECKLIST.md`, and `.agents/skills/flywheel-verify/SKILL.md`. It refuses existing targets and does not change native instruction files, install anything, execute project code or configure CI. Inspect the files, replace starter inventories with the complete actual product inventory, load the policy in native instructions, and qualify project-real recipes/runners. `.agents/skills/` is a delivery location, not a claim that every harness discovers it automatically. See [adoption](docs/adoption.md).

The companion gate is opt-in tooling, not required to read the single-file policy. To use it in another repository, copy `scripts/flywheel.py` there and invoke it with that repository's records:

```sh
python3 scripts/flywheel.py snapshot --repo /path/to/repository
python3 scripts/flywheel.py gate --repo /path/to/repository \
  --plan docs/2026/20261205.00/verification/plan.json \
  --receipt docs/2026/20261205.00/verification/receipt.json
```

These example paths illustrate layout, not a claim those consumer records already exist. Templates are deliberately non-passing until populated with real inputs and observations. `snapshot` is read-only and includes tracked and nonignored untracked source bytes/paths/modes; it excludes change dossiers to avoid circular evidence hashes. Exact acceptance, recipes, inventories and artifacts are independently pinned. See [limitations and remote artifact handling](docs/evidence.md).

## What the gate does and does not prove

The gate rejects incomplete inventory mappings, stale content/plan/recipe/environment digests, non-independent actor/context declarations, missing two-harness runs, missing native/action/effect/recording/cleanup artifacts, zero-run outcomes, missing learned-check sensitivity, missing outside review/final verdict, and unbound production-approval records.

**It validates supplied evidence metadata. It does not authenticate agents or humans, inspect recordings for behavioral truth, run arbitrary product tests, or enforce permissions on other tools.** A determined author can fabricate metadata. Protected CI, trusted reporters, immutable artifacts, qualified reviewers and human-controlled production credentials must supply that trust boundary. No Flywheel command publishes or deploys.

## Develop Flywheel

```sh
python3 scripts/run_checks.py
python3 scripts/check_repository.py
```

Self-tests validate the gate implementation. They are not a claim that a consumer web app, Android/iOS app, or Isaac Sim project has been tested. The independent verification guide is [here](docs/testing/verification.md). Current change records live under [docs/2026/](docs/2026/README.md). The repository CI is a quality/self-test lane, not a configured production release system.

## Sources and licensing

Flywheel's original work is MIT, preserving this repository's existing [LICENSE](LICENSE). It synthesizes compatible ideas from pstack, gstack, Superpowers, Anthropic's testing/review resources, OpenAI's curated skills and Gemini CLI's public contributor skills. Vendored snapshots retain their own MIT/Apache licenses and notices; Flywheel's MIT license does not relicense them. Restricted Claude Security content is not redistributed or incorporated. No claim is made to have downloaded every skill from every marketplace, or to have found an official Google verification package where none was established. See [source coverage and exclusions](docs/provenance.md).

Contributions: [CONTRIBUTING.md](CONTRIBUTING.md). Security: [SECURITY.md](SECURITY.md).
