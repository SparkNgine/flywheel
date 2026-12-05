# Domain adapter contract

Last updated: 2026-12-05

These are **requirements for project-owned recipes**, not installed drivers or claims of executed platform coverage. Reuse the repository's actual tools and qualified infrastructure. Each adapter must expose identity, usable readiness, public actions, authoritative observation, recording, negative controls and owned-resource cleanup.

## Web

Start the real development services and dependencies. Pin source/build, account/role, flags, data and browser version. Use actual navigation, accessible controls and browser events, including reload/reopen and relevant viewports. Wait on observable readiness, not unconditional sleeps or a universal `networkidle` rule. Capture action/result screenshots/video and traces; check network, console, accessibility and relevant storage independently. Authentication redirects, denied roles and persisted effects need their own predicates. Fresh observations precede stale element references. Headless/browser choice follows the required claim, not a blanket preference.

## Android and iOS

For Android, build/install on an Android Studio-managed emulator or assigned device. For iOS, use the Xcode iOS Simulator or assigned Apple device. Supported cross-platform apps require both lanes. Pin app package/build and OS/device, permissions, fixture, orientation/lifecycle and network condition. Drive actual UI, background/restore, permission denial, navigation and persistent state. Record emulator/simulator screenshots/video plus native assertions and logs. A simulator pass does not establish physical camera, Bluetooth, power, thermal or real-device behavior; add those lanes where required. Missing hosts become `requires-remote` obligations, not passes through a web preview.

## Robotics and simulation

The initial reference is NVIDIA Isaac Sim, **not a universal or prequalified robotics definition**. The project must accept a concrete scenario set, assets/world versions, robot model, controller/firmware, physics time step, sensors/latencies/noise, seeds, start state, observation oracle, collision/workspace constraints, and thresholds with units. Record simulation video and native telemetry/assertions; evaluate meaningful repeatability rather than one attractive rollout.

Cover intended task completion and relevant stop/recovery, limits, collisions, stale/lost sensors, dropped communication and degraded operation. Verify the controller actually executed rather than replaying an animation. Keep mocked sensors, software-in-loop, hardware-in-loop and physical trials distinct. Simulation cannot certify real-world human safety. Hardware trials require qualified operators, approved physical boundaries and separate existing authority. If no accepted robotics oracle exists, specification/qualification is blocked; do not fabricate pass thresholds.

## API, worker, webhook, library, CLI and infrastructure

Exercise the real supported command/endpoint/public interface or executable consumer, not an internal setter. Use isolated data and approved dependencies; observe completion through authoritative readback. Cover invalid/unauthorized input, cancellation, timeouts, retries, duplicate delivery and recovery where the contract exposes them. Record native reports and an actual caller/terminal session. Infrastructure dry runs must be checked for actual file/network/ref effects and do not alone prove successful deployment.

## One-way integration adapters

- **Deletion:** owned disposable fixtures; exact before/after target inventory; cancellation; restoration and real backup limits. Never practice on user-owned data.
- **Mail:** sink/provider sandbox and controlled test recipients; envelope/content identity, provider limits, deduplication, failure, unsend-window and delivery/readback. No live test messages.
- **Stripe/payments:** prove actual non-live mode/account, sandbox objects and synthetic payment methods; success/decline, idempotency, retries, webhook authenticity/order and ledger effects. Never place live keys or real payment data in evidence.
- **Publishing:** private authenticated preview/test track, access/readback and artifact identity, failure and withdrawal/recovery behavior. Public previews count as publication and need authorization.

The human approves only after independent development verification is complete, and only for the pinned production artifact/environment/one-way scopes.
