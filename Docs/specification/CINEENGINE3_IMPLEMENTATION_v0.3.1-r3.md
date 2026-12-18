# CineEngine 3 — Standalone Cinematic Rendering Service

**Document status:** implementation specification (greenfield project)  
**Suggested repository:** `cineengine3-service`  
**Target:** Apple Silicon M5 Max, 64 GB unified memory, local macOS workstation  
**Rendering stack:** Unreal Engine 5 + MetaHuman, Apple Metal  
**Version:** 0.3.1-r3 planned (schema, lifecycle, process-isolation, frame-layout, and companion bootstrap/daemon assets)

### Changes in 0.3.1 (through rev 3)

- Split authored/approved audio plans (segment durations and checksums) from compiler-resolved timeline sample offsets; added `language` and `status` to `audio-plan.schema.json`. §7, §10.3, §10.5.
- Separated `face_bake` jobs/artifacts from audio-only jobs so actor swaps reuse approved speech without re-running audio synthesis. §9, §10.10.
- Defined canonical shot directory layout (`warmup/`, `handles_pre/`, `frames/`, `handles_post/`) for progress counting, disk preflight, and shot-boundary resume. §2, §7, §9.
- Specified POSIX process-group isolation (`start_new_session=True`), `SIGTERM` -> `SIGKILL` escalation, and Keychain/`0600` token fallback under `launchd`. §2, §8.
- Added missing routes (`approve` audio plan, `migrations`, `face-bakes`), missing contract schemas (`environment`, `style`), UUID `project_id` alignment, and reflow/spatial cache-invalidation rules. §4, §7, §8, §10.8, §10.9.
- Added companion setup artifacts: `scripts/bootstrap-macos.sh`, `scripts/com.cineengine3.worker.plist.template` (`Aqua` user agent running under `caffeinate -i` with 30 s `ExitTimeOut`), and `.env.example`. §4, §12.

## 1. Instructions to the implementation team / coding agent

Create a **new, independent repository and service**. Do not modify an existing animation project or depend on its internals. CineEngine 3 must be usable from another application via a versioned API and must also include a minimal local operator interface.

Work runs on two tracks from day one:

- **Track A (human operator on the target Mac):** Epic account, MetaHuman acquisition, Unreal setup, the feasibility spikes in §13 and visual review. A coding agent cannot do these steps unattended.
- **Track B (coding agent):** repository, contracts, catalog, revisions, queue, worker, mock backend and tests. Track B may define the Unreal bridge interface and render-package contract, but writes no Unreal-specific implementation until the Track A gate for that feature has passed and its results are recorded in `docs/compatibility.md`.

### Non-negotiable requirements

- Photorealistic, full-body human actors with skeletal and facial rigs, realistic materials, clothing, and natural movement.
- Three simultaneously active actor slots initially (`A`, `B`, `C`); an expandable catalog of independently replaceable character assets.
- No hardcoded character identities, stories, environment, language, or dialogue in the engine.
- A movie can use many different actors across its scenes. Only required actors are resident during each scene.
- Script-driven scene compilation, dialogue, motion, camera direction, lighting, and artifact export.
- Dedicated audio engine: independently swappable voice profiles, audio-first lip sync, Foley, ambience, music, spatial mixing, master/stem export, and audio-only remix jobs.
- Local-first operation on macOS; external AI or cloud rendering is optional, explicitly configured, and never silently invoked.
- Observable, cancellable, persistent render jobs with validated inputs and reproducible manifests.
- No invented performance benchmarks or fabricated Unreal APIs. Label placeholders, mock results, unavailable adapters, and incomplete integrations clearly.

## 2. Architecture & Unreal Bridge Contract

Use a single active GPU render job on the Mac at first. Keep render work out of the web server request thread. An optional AI director is strictly an API client returning draft revisions.

- **Render package:** one directory per job (or per shot range on resume) described by `contracts/render-package.schema.json`.
- **Shot frame layout:** each shot output directory isolates frame roles into `warmup/`, `handles_pre/`, `frames/` (deliverable `0..N-1`), and `handles_post/`. Progress counters, deliverable verification, and shot-boundary resume count only `frames/`; disk preflight counts all four subdirectories.
- **Two Unreal steps:** (1) editor script builds the Level Sequence and MRQ configuration from the package and exits; (2) MRQ command-line render executes that sequence.
- **Headless operation on macOS:** run `com.cineengine3.worker` in the user's `Aqua` login session via `/usr/bin/caffeinate -i .venv/bin/python -m service.worker` so idle sleep is inhibited while allowing display shutoff. Switch `-i` to `-di` only if Spike A3 requires an awake display.
- **Watchdog:** spawn every Unreal subprocess with `start_new_session=True` and record child PIDs (including `ShaderCompileWorker` and `CrashReportClient`). On timeout or cancellation, send `SIGTERM` to the process group, escalate to `SIGKILL` after the grace window, terminate tracked detached helpers, retain logs as artifacts, and mark timed-out jobs `failed` with `failure_kind: "timeout"`.

## 3. Repository Layout

```text
cineengine3-service/
├── README.md
├── CINEENGINE3_IMPLEMENTATION.md
├── .env.example
├── pyproject.toml
├── service/
│   ├── api/
│   ├── catalog/
│   ├── compiler/validators.py
│   ├── jobs/
│   ├── worker/
│   ├── adapters/
│   ├── audio/
│   ├── postprocess/
│   └── persistence/
├── plugins/visualization/earth_sun/
├── contracts/
│   ├── scene.schema.json
│   ├── character.schema.json
│   ├── environment.schema.json
│   ├── style.schema.json
│   ├── voice.schema.json
│   ├── audio-plan.schema.json
│   ├── render-package.schema.json
│   ├── visualization-plugin.schema.json
│   └── render-manifest.schema.json
├── unreal/Config/Presets/
├── scripts/
│   ├── bootstrap-macos.sh
│   └── com.cineengine3.worker.plist.template
├── tests/
│   ├── unit/test_validators.py
│   └── contract/
│       ├── test_contracts.py
│       └── fixtures/valid_contracts.json
└── docs/
    ├── compatibility.md
    └── implementation-plan-r3.pdf
```

## 4. API & Lifecycle Summary

Base URL: `http://127.0.0.1:8080/api/v1`. Every request requires the per-install bearer token (macOS Keychain with non-interactive ACL or `0600` file fallback at `~/Library/Application Support/CineEngine3/api-bearer-token`), valid `Host`, studio-only CORS, and matching `Origin`.

Key routes: `/health`, `/ready`, `/capabilities`, `/characters[/{id}/revisions]`, `/assets`, `/voices[/{id}/revisions]`, `/audio-assets`, `/projects[/{id}/revisions|/migrations|/cast-swaps|/validate]`, `/projects/{id}/audio-plans[/{revision_id}/approve]`, `/projects/{id}/audio-previews`, `/projects/{id}/audio-mixes`, `/projects/{id}/face-bakes`, `/audio-jobs/{job_id}[/cancel]`, `/director/plan`, `/renders[/{job_id}|/{job_id}/cancel|/{job_id}/artifacts[/{artifact_id}]]`.

```text
queued -> validating -> preparing -> rendering -> compositing -> encoding -> verifying -> succeeded
worker lost or restarted mid-job -> interrupted -> (resume at shot boundary using frames/) -> preparing
queued -> cancelled
other active states -> cancel_requested -> cancelled
```

Recorded audio is the production path for Urdu and Arabic until a TTS voice achieves `listening_test_passed`. Missing/unapproved audio plans, language mismatches, disallowed mix licenses, and unverified TTS locales return HTTP `409`.

## 5. Phased Implementation Roadmap

| Phase | Weeks | Track A (human, target Mac) | Track B (coding agent) | Exit gate |
|---|---|---|---|---|
| 0 Feasibility | 1–2 | Run `bootstrap-macos.sh`; test `launchd` plist under `caffeinate -i`; 240-frame MRQ CLI render (1 & 3 MetaHumans); locked-screen & display-sleep checks; token read; process-group kill (`ShaderCompileWorker`); 10 s offline face bake; RTL Nastaliq + Devanagari burn-in | Repo, 7 schemas, Pydantic v2 validators, catalog, revisions, SQLite (WAL) queue with leases, mock backend, contract & unit tests | Written go/no-go per feature in `docs/compatibility.md`; face fallback chosen |
| 1 Bridge | 3–4 | Build benchmark sequence by hand, then from a render package | Render-package builder, 2-step Unreal bridge, POSIX process-group watchdog, disk preflight, manifest | Unattended JSON-to-MP4 render; slot swap with two compatible identities |
| 2 Audio vertical | 5–6 | Listening tests; record sample Urdu/Arabic segment clips | Recorded import, 1 local TTS provider, approval route, `face_bake` jobs, offline 48 kHz mixer, stems, stream-copy remux | Three independent voices; lip sync <= 1 frame (24 FPS); GPU-free music remix |
| 3 End to end | 7–8 | Visual QA rubric (identity, hands, eye-lines, lip sync, clothing clipping, framing) | Multi-scene compile, `reflow` + transition handles, overlays, RTL burn-in + glyph check, `interrupted` shot resume | One-minute multi-scene demo with measured 1080p numbers |
| 4 Next | 9+ | Asset growth | Studio UI, Foley automation, visualization plugins (Earth/Sun first), AI director, 4K presets | Each feature ships only after its own validation |
