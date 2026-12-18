# Avatar Live — real-time avatar rendering service

**Version:** 0.2.2, proposed consolidated revision, December 17, 2026.  
**Status:** design and acceptance criteria; no implementation or hardware results claimed.  
**Proposed repository:** `avatar-live-service`, independent of Q/CineEngine 3.  
**Target:** one rights-cleared rigged avatar; local camera and microphone; 1920×1080 output at a selected rational frame rate near 30 FPS.  
**Reference workstation:** Apple Silicon M5 Max, 64 GB unified memory; record actual SKU, OS, and available storage before testing.

This draft consolidates the complete original plan with the useful v0.2.1 changes. It replaces unresolved numeric cross-references with named gates, separates session and recording lifecycles, and defines the previously unspecified timing and output decisions. Its instructions describe future implementation work; they do not establish authorization to install or run software.

## 1. Product scope and execution tracks

Build a local-first virtual presenter driven by a consenting operator's face and head performance. Render an original or licensed MetaHuman at interactive speed with synchronized microphone audio, visible synthetic-output labeling, local preview, explicit recording, and basic operator controls.

MVP: one active avatar and session, head-and-shoulders composition, camera-driven face/head tracking, passthrough audio, a tested lighting preset, and a verified 1080p recording. An approved catalog can contain many avatars; selection occurs between sessions initially. Upper-body gestures are authored animation, not a claim of tracked body capture.

Later gates cover audio-driven facial fallback, voice effects/conversion, embedded browser media, external streaming, virtual camera, and packaged deployment. Multi-avatar scenes, arbitrary identity replacement, full-body capture, frame-by-frame generative video, 4K60, model training, and offline MRQ exports are outside MVP.

Track A: a human operator performs account, asset, permission, device, and visual setup on the target Mac and runs feasibility tests. Disposable Unreal/native prototypes are allowed to investigate feasibility; mark them as experiments and retain commands and results.

Track B: implement independent contracts, configuration, catalog, session/recording state, API authentication, resource ownership, mock adapters, and tests. Production Unreal/output adapters require the corresponding Track A gate. Do not block feasibility by forbidding the prototype needed to test an integration. No concurrent agents are required by this plan.

## 2. Architecture decision and independence

Use a persistent real-time Unreal renderer with a rigged avatar. Camera pixels provide tracking input; the service emits newly rendered avatar frames. Use live rendering rather than cinematic MRQ or path tracing.

Avatar Live has its own repository, port 8090, `AVATAR_*` configuration, database, tokens, process ownership, and runtime root `~/Library/Application Support/AvatarLive/`. It has no runtime import, database, worker queue, or UI dependency on Q/CineEngine 3. A future asset exchange format is an independently versioned proposal, not an already validated shared contract.

On one Mac, benchmark in-engine MetaHuman Live Link first. Epic recommends this arrangement to reduce contention between separate GPU-heavy Unreal and Live Link Hub processes. Audio-driven face mode and camera-driven face mode must have one declared owner per facial channel. [Epic real-time guidance](https://dev.epicgames.com/documentation/metahuman/realtime-animation-for-metahumans-in-unreal-engine?lang=en-US).

## 3. Runtime planes and device ownership

| Plane | Responsibility and boundary |
| --- | --- |
| API/coordinator | Configuration, rights-aware catalog, sessions, recording requests, resource locks, health, and metrics. No raw media in JSON. |
| Capture/tracking | One declared capture owner per device. Translate device timestamps and track facial/head motion using the tested engine path. |
| Render | One persistent Unreal process, validated avatar binding, calibrated camera, real-time quality preset, explicit frame pacing. |
| Program audio | Capture once, optional verified processing, drift handling, bounded delay, program monitoring, and recorder feed. |
| Output | Proven frame extraction, color conversion, hardware encoding where verified, muxing, preview, and owned recording segments. |
| Studio | Local device/permission status, calibration, avatar selection, start/stop, mute, recording status, and actual metrics. |

The first experiment should use a documented in-engine capture source. Record which executable owns camera and microphone capture and how program audio reaches the recorder. Do not open the same device independently in a browser, native helper, and Unreal unless that exact topology passes a coexistence test. Device discovery must not silently start capture.

The media adapter contract records buffer format, size, timestamp/timebase, source epoch, frame/sample identifier, ownership, release lifetime, and failure behavior. These are design requirements, not invented Unreal API signatures. Use a local authenticated IPC/control channel; choose its transport after the feasibility experiment.

## 4. Platform and compatibility decisions

Pin exact Unreal patch/build, MetaHuman/plugin versions, models, macOS, Xcode/SDK, Python, Node, native bridge build, FFmpeg if used, avatar revisions, and preset. Record editor versus packaged mode explicitly.

Epic currently documents camera/audio real-time facial sources on macOS. This establishes a candidate workflow, not compatibility of every historical patch or a distributable executable. Markerless body capture is a distinct experimental Windows-only feature. [Real-time prerequisites](https://dev.epicgames.com/documentation/metahuman/realtime-animation-for-metahumans-in-unreal-engine?lang=en-US), [body-capture prerequisites](https://dev.epicgames.com/documentation/metahuman/metahuman-animation-from-mono-video-capture-in-unreal-engine).

Use the exact-version [macOS/Xcode matrix](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine). Verify first-run camera/microphone permissions interactively under the executable identity used in production. Record permission revocation and login-session behavior. Editor-hosted operation is an acceptable first release; packaging requires an independent gate, permission metadata, and repeatable installation.

Hardware ray tracing, Nanite, strand hair, and advanced cloth are optional preset decisions. Start with tested real-time lighting and hair cards. Pixel Streaming is a candidate because Epic documents Mac/VideoToolbox support; test the chosen plugin generation, engine patch, audio path, authentication, and latency before selecting it. [Pixel Streaming reference](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-pixel-streaming-reference).

## 5. Hardware and resource policy

Record actual chip/core configuration and unified memory; do not equate unified memory with dedicated VRAM or infer throughput from its capacity. Record power mode, attached displays, camera/mic models, native device formats, free SSD space, memory pressure, and competing applications.

Use a stable camera position, controlled frontal lighting, and headphones. Prefer native arm64 tools. Keep GPU-heavy cinematic work off the machine during live benchmarks. The live service owns one renderer and one active media session; limits apply across multiple API/worker processes. Do not procure an alternative workstation until measured capability or performance failures justify it.

## 6. Performance objectives and definitions

All numbers below are proposed acceptance targets, not observations. Evaluate each output preset and frame rate separately. A 1080p container does not prove native 1080p rendering or stable cadence.

| Metric | Proposed release criterion |
| --- | --- |
| Encoded dimensions | Exactly 1920×1080; fixed selected frame rate, no silent rate change. |
| Frame interval | `1000 * den / num` ms: 33.333… at 30/1; 33.366… at 30000/1001. |
| Missed/repeated presentation slots | At most 1% over the combined 10-minute run; report counts, bursts, and effective delivered frame rate. |
| Freeze detection | No unplanned sequence with no newly rendered frame for more than 250 ms; distinguish unchanged scene content from repeated buffer/frame IDs. |
| Frame timing | Report render critical-path p50/p95/p99, tracking frequency, output cadence, encoder backlog, and queue age. |
| Local video delay | Aim for p95 no greater than 300 ms on the declared preview path; report p50/p95/p99 and maximum. Lower delay is preferred. |
| Program A/V offset | Absolute offset p95 within one selected output-frame interval; maximum within two intervals during steady state. Log startup/recovery transients separately. |
| Sustained run | 30 minutes with recording: no crash, unbounded queue, monotonic growth in memory, or sustained swap-related overload. Define overload thresholds in the tested preset. |

Compute missed slots using timestamps and frame lineage, not only pixel hashes or muxed frame count. A still avatar can produce identical image content legitimately. CFR encoding may duplicate a frame to keep valid cadence; count that duplication as missed render work. Exclude planned pauses from steady-state timing but report their duration and counts.

Presets: `draft` 720p30, `live_1080p` optimized 1080p near 30 FPS, and optional higher-quality/60 FPS experiments. Record input, tracker, internal render, and encoded output resolutions separately. Upscaled output must be labeled. Quality adaptation may change only declared settings, with metrics and operator notification; resolution/rate changes requiring encoder renegotiation close the segment first.

## 7. Clock, queue, and presentation contract

Use a host monotonic session clock with nanosecond timestamps and an explicit epoch. Preserve original device/media timebases and conversion parameters. The program audio sample timeline is the presentation reference; map it to the host clock and map video/pose timestamps into that reference. Never use wall-clock arrival times as a substitute for source time.

Track video source timestamp, tracker result timestamp, render submission/completion, encoder submission/completion, and presentation time where exposed. Preserve pose/source provenance when supported. If the solver does not expose source timestamps, label that segment's provenance unavailable and measure facial-response delay externally; do not invent a per-stage latency.

Maintain exact rational frame/sample conversion with cumulative accounting. At 48 kHz, 30/1 FPS is 1,600 samples per frame; 30000/1001 FPS is 1,601.6 samples per frame. Do not round independently for each frame. Resample gradual audio-clock drift within tested limits and record correction; treat device resets/discontinuities as a new source epoch with an explicit recovery policy. [Apple capture-session clock](https://developer.apple.com/documentation/avfoundation/avcapturesession).

Choose a bounded program presentation delay from measured branch timing. Schedule rendered performance and program audio against the same source timeline. A private low-latency microphone sidetone is a separate monitor mode; it is not the recorded program audio. Measure both modes and avoid feedback.

Initial queue limits for experiments: latest-frame video input with no growing FIFO; at most two pending video buffers at renderer/encoder handoff; bounded pose history; audio buffer delay capped at 300 ms, including deliberate program compensation. Tune limits from measurements and report actual values. Drop stale video work and log it. If a branch exceeds the approved delay persistently, enter `degraded`, reduce permitted load, or stop; never hide growing latency. Optional voice processing must fit the same budget or remain disabled.

## 8. Avatar catalog, profiles, and calibration

Every session pins immutable avatar, rig, retarget, face, environment, and render-preset revisions. Store license/consent references locally and validate rig bindings before start. IDs identify catalog items; engine paths are installation-specific adapter bindings. An `actor.*` alias may be imported only through a tested exchange mapping, not by assuming prefix equality establishes compatibility.

Illustrative proposed manifest, pending a complete Draft 2020-12 schema:

```json
{
  "schema_version": "1.0",
  "id": "avatar.original_presenter",
  "revision": 1,
  "display_name": "Original Presenter",
  "rig_family": "metahuman",
  "asset_ref": "asset.presenter.rev1",
  "rig_profile": {"id": "rig.metahuman", "revision": 1},
  "retarget_profile": {"id": "retarget.presenter", "revision": 1},
  "face_profile": {"id": "face.presenter", "revision": 1},
  "default_environment": {"id": "env.neutral_studio", "revision": 1},
  "default_voice_mode": "passthrough",
  "status": "unverified",
  "license_record": "license.original_presenter"
}
```

Registration stages an unverified asset. Only validated, rights-cleared revisions can enter a real session. Calibrate neutral pose, head orientation, mirroring, scale, eye line, camera composition, and face-channel limits. Test teeth, eyes, blinks, head turns, speech, hair, and clothing against a repeatable performance. Avatar changes require stop/rebind/start initially.

On lost/invalid tracking, blend to a declared neutral/idle pose over a tested interval and display degraded status. If no confidence signal exists, use sample age/validity and label confidence unavailable. Blend recovery from valid data. Never reveal raw camera pixels automatically. Audio-driven face fallback requires its own verified capability and explicit operator policy.

## 9. Program audio and recording consent

Baseline is live microphone passthrough, not STT followed by TTS. Normalize program processing to tested 48 kHz PCM, with explicit channels and sample format. Keep capture callbacks nonblocking. Report gain/mute state, peak levels, underruns, overruns, resampling, and measured delay.

A final program recording includes rendered avatar video and program audio only after the operator starts recording. Separate raw-camera archives or isolated raw microphone files require distinct opt-in and retention policy. Passthrough program audio may contain the original microphone waveform; the UI must make this clear. The raw-capture-disabled flag does not mean program recordings are silent.

Optional character effects or licensed voice conversion use capability status (`unavailable`, `unverified`, `verified`) separately from policy (`enabled`/`disabled`) and locale/quality evidence. `recorded_only` is not a live-adapter readiness value. Validate delay, intelligibility, performance timing, rights, and bypass transitions. Do not include identity cloning as an MVP feature.

## 10. Frame egress, encoding, and recording

Gate EGRESS must demonstrate: render surface -> timestamped buffers -> selected encoder -> synchronized program audio -> finalized playable file. Document dimensions, pixel format, stride, transfer/copy count, buffer lifetimes, GPU readback cost, and backpressure. Prefer a validated direct renderer path; any native bridge or CPU-copy path must fit the measured budget. Screen capture can be an explicitly labeled experiment, not evidence of direct renderer export or native render resolution.

Use H.264 with AAC in MP4 as the initial deliverable; verify actual hardware encoder use, low-latency settings, selected rational frame rate, bitrate constraints, and color properties. Define input/output primaries, transfer function, matrix, range, and tone mapping. Record and inspect the decoded result for washed-out colors, clipping, cadence, sync, and audio priming/delay. Do not silently label software encoding as hardware encoding.

Each recording has UUID, session attempt, immutable configuration hash, timestamps, segment paths, encoder mode, metrics, consent choices, and verification result. State:

```text
requested -> starting -> recording -> finalizing -> verifying -> succeeded
requested/starting -> failed
recording/finalizing/verifying -> failed | interrupted
```

A worker crash marks unfinished recordings interrupted after reconciliation; it does not claim successful finalization. Use bounded independently finalized segments or a proven recoverable fragmented-container strategy. Gate RECORDING must demonstrate recovery after forced termination. Merge/remux verified segments into a final MP4 only after checks pass. A failed recording may leave the live session running if preview/audio remain healthy; reflect independent statuses.

Before recording reserve space for capped encoded bitrate, audio, segment duration, mux overhead, scratch/finalization, and minimum free-space reserve. Define a maximum duration or rolling quota. Check free space during recording; finalize/stop before exhausting the reserve. Release reservations on terminal outcomes. Preserve partial artifacts with failure metadata; remove only service-owned temporary files according to retention policy. Never expose arbitrary filesystem paths in the API.

## 11. Control API, authentication, and lifecycle

Base URL: `http://127.0.0.1:8090/api/v1`. Bind loopback by default. Authenticate protected requests with a per-install bearer token from validated Keychain access or an owned `0600` fallback file. Same-origin Studio is preferred. Use an explicit Host allowlist; validate browser Origin against configured local origins. Authenticated CLI clients may omit Origin.

CORS preflight for allowed origins/methods/headers is handled before bearer authentication and carries no privileged response data. Actual protected requests require authentication. Reject disallowed origins; do not place tokens in URLs or logs. Define local token provisioning/pairing for the operator UI. Browser metrics use authenticated polling initially. Optional SSE uses fetch with an Authorization header and bounded reconnect/cursor behavior; native EventSource has no custom-header option. [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS), [EventSource constructor](https://developer.mozilla.org/en-US/docs/Web/API/EventSource/EventSource).

| Method | Route | Contract |
| --- | --- | --- |
| GET | /health | Coordinator liveness; protected, no capture side effects. |
| GET | /ready | Dependency/configuration readiness for the selected backend; permission/device availability without starting capture. |
| GET | /capabilities | Backend type, editor/packaged mode, verified features, evidence/build identifiers, and policy flags. |
| GET | /devices | Stable registered IDs, supported formats, availability and permission status. |
| GET / POST | /avatars | List immutable revisions or stage a manifest for validation. |
| POST | /sessions | Create draft configuration and UUID. |
| GET / PATCH | /sessions/{id} | Read state/configuration or update permitted fields with revision precondition. |
| POST | /sessions/{id}/start | Idempotent asynchronous start; respond 202 with operation/state URL. |
| POST | /sessions/{id}/stop | Idempotent stop, including while loading/degraded; release session capture/output resources. |
| POST | /sessions/{id}/recordings | Explicit idempotent recording request with disk reservation; return 202. |
| POST | /sessions/{id}/recordings/{recording_id}/stop | Idempotent asynchronous finalize request. |
| GET | /sessions/{id}/metrics | Timestamped metrics, units, sample window, unavailable values and reason. |
| GET | /sessions/{id}/events | Optional authenticated fetch-based SSE with monotonic event cursor. |
| GET | /recordings/{id} | State, verification and owned artifact IDs. |
| GET | /recordings/{id}/artifacts/{artifact_id} | Authorized finalized/recoverable artifact retrieval. |

Require `Idempotency-Key` headers on start and recording creation. Scope keys by installation/client, route, resource, and normalized body hash; retain them through the operation and at least 24 hours after completion. Same key/body returns the existing operation; same key with a different body returns 409. Use atomic transactions and a session generation to serialize starts and prevent stale owners from publishing.

Session state:

```text
draft -> validating -> loading -> ready -> running
running -> degraded -> running
validating/loading/ready/running/degraded -> stopping -> stopped
validating/loading/ready/running/degraded/stopping -> failed
```

`ready` means dependencies loaded; `running` requires capture, valid render output and program audio readiness for the configured mode. Recording readiness is separate. A stopped session is terminal; create a new session for another run. Only explicitly permitted visual/audio controls may change while running; device, avatar, timing, resolution, or encoder changes require a new session/segment as documented.

Typed failures: `validation`, `dependency`, `permission`, `device_lost`, `timeout`, `renderer_crash`, `encoder`, `verification`, `disk`, `resource_busy`, `internal`. Use 401 authentication, 403 forbidden action/origin, 409 conflict, 422 invalid configuration, 503 unavailable dependency, and 507 insufficient storage. Return a stable error code, message, retryability and correlation ID without secrets. Define all schemas in OpenAPI before production adapters.

Illustrative draft configuration; the API assigns `session_id` and attempt fields:

```json
{
  "schema_version": "1.0",
  "slug": "presenter-test",
  "avatar": {"id": "avatar.original_presenter", "revision": 1},
  "video_input": {"device_id": "camera.registered", "width": 1920, "height": 1080, "fps": {"num": 30000, "den": 1001}},
  "audio_input": {"device_id": "microphone.registered", "sample_rate_hz": 48000, "channels": 1},
  "tracking_mode": "camera_face",
  "voice_mode": "passthrough",
  "render_preset": {"id": "live_1080p", "revision": 1},
  "output": {"width": 1920, "height": 1080, "fps": {"num": 30000, "den": 1001}, "local_preview": true, "external_stream": false, "synthetic_avatar_label": true}
}
```

## 12. Operator experience and output stages

Initial operator controls: choose registered avatar/camera/mic; inspect permissions; calibrate; select preset; start/stop; mute and monitor; explicitly record; inspect degraded state, timing, drops, and artifact verification. Confirm recording includes program microphone audio. Show backend identity and synthetic-avatar labeling continuously.

First release may pair a basic local dashboard with a clearly identified Unreal viewport. The UI must not pretend that an unavailable embedded preview exists. Embedded browser video is a later transport gate; browser control must remain usable without it. Only an explicit input-preview action may show raw camera pixels.

External WebRTC/RTMP/virtual-camera outputs are disabled until separately validated. Test transport authentication, audio/video mapping, browser autoplay/permissions, reconnect, extra latency, and encoder load. Disabling external streaming must also keep signalling/relay services local and prevent unintended public bindings. No cloud transmission occurs by default.

## 13. Proposed separate repository layout

```text
avatar-live-service/
├── README.md
├── AVATAR_LIVE_RENDERING_PLAN.md
├── .env.example
├── .gitignore
├── pyproject.toml
├── service/
│   ├── api/
│   ├── session/
│   ├── catalog/
│   ├── config/
│   ├── devices/
│   ├── adapters/{renderer,tracking,audio,output}/
│   ├── metrics/
│   └── persistence/
├── native/macos/
├── unreal/
│   ├── AvatarLive.uproject
│   ├── Config/
│   ├── Content/
│   └── Plugins/
├── studio/src/
├── contracts/
│   ├── avatar.schema.json
│   ├── session.schema.json
│   ├── recording.schema.json
│   ├── capability.schema.json
│   ├── metrics.schema.json
│   └── openapi.yaml
├── benchmarks/
├── experiments/
├── examples/
├── scripts/
├── tests/{unit,contract,hardware,browser}/
└── docs/
    ├── compatibility.md
    ├── setup-macos.md
    ├── benchmark.md
    ├── operator-guide.md
    ├── decisions/
    └── runtime-ownership.md
```

Create the `.uproject` through the pinned engine rather than fabricating its contents. Pin Python/UI dependencies and tool versions once selected. Store licensed source binaries through an approved LFS/content workflow; exclude private assets, tokens, recordings, caches, Unreal generated files and runtime database from Git. Separate owned catalog metadata, recording segments, final artifacts, logs and temporary files in the runtime root.

## 14. Configuration and workstation setup

Use one typed settings loader shared by API, worker, CLI, and setup tools. Precedence: explicit CLI flags, process environment, selected `.env`, defaults. Normalize empty optional paths to unset; validate required production paths. Load configuration using an absolute file path under launchd. Settings and capabilities must distinguish mock from real rendering.

```dotenv
AVATAR_HOST=127.0.0.1
AVATAR_PORT=8090
AVATAR_DATA_DIR=
AVATAR_TOKEN_FILE=
AVATAR_KEYCHAIN_SERVICE=com.avatarlive.local-api
AVATAR_RENDER_BACKEND=mock
AVATAR_UNREAL_PROJECT=
AVATAR_UNREAL_EXECUTABLE=
AVATAR_MAX_SESSIONS=1
AVATAR_MAX_ACTIVE_AVATARS=1
AVATAR_WORKING_AUDIO_SAMPLE_RATE=48000
AVATAR_DEFAULT_FPS_NUM=30
AVATAR_DEFAULT_FPS_DEN=1
AVATAR_MAX_PROGRAM_DELAY_MS=300
AVATAR_RECORDING_MAX_MINUTES=30
AVATAR_RECORDING_MIN_FREE_GIB=20
AVATAR_EXTERNAL_STREAMING_ENABLED=false
AVATAR_RAW_CAPTURE_RECORDING_ENABLED=false
AVATAR_AUDIO_EFFECTS=disabled
```

The recording reserve is a proposed initial policy to validate, not a measured storage requirement. Add encoder bitrate/segment settings to a versioned recording profile. Reject contradictory or unrecognized configuration.

Provide separate read-only preflight, runtime initialization/token provisioning, and agent-management commands after implementation. Preflight validates architecture, selected engine/Xcode, actual SDK/tool availability, permissions, dependencies, path ownership and output space before state changes. Do not register an unimplemented worker. Record installation commands and versions in the setup guide.

## 15. Gate 0 and repeatable benchmark protocol

Each named gate records exact build/asset/preset, operator/date, commands or UI actions, raw metrics, artifact hashes/paths, result, known limitations and go/no-go decision. The following are required for the production live-recording path:

| Gate | Test and required evidence |
| --- | --- |
| PLATFORM | Exact Mac/toolchain and editor-hosted source work; packaged mode stays unverified until separately tested. |
| CAPTURE | Camera/mic source ownership, permission prompts/revocation, negotiated formats, timestamps and clean release. |
| FACE | At least two minutes of speech, expressions, blinks and head turns; stable identity; single facial-channel owner; quality review. |
| EGRESS | Rendered frames and program audio reach the chosen encoder/muxer; timestamped two-minute file decodes correctly; measured transfers and encoder mode. |
| SYNC | Instrumented transport timing plus independent facial-response observation; offsets and drift measured at start/end and through the run. |
| SESSION | Stop during loading/running/degraded, repeated start requests, competing process start, and explicit restart behavior. |
| RECOVERY | Kill worker and renderer separately, disconnect device, and interrupt recording; no unrelated process affected or stale owner restarted automatically. |
| DISPLAY | Unfocused/minimized editor, screen lock, display off, and logout tested separately; limitations explicitly stated. |
| RECORDING | Bounded recording segments, forced termination recovery, low-space refusal/stop, final decode/cadence/color/audio checks. |

For SYNC, use a common visible/audible stimulus and an external high-frame-rate observer or equivalent calibrated method for end-to-end timing. An input flash that the face solver ignores will not appear in an avatar render. Route diagnostic markers through the same frame/audio path to test transport and buffers; then test speech/mouth/head response separately. State measurement precision and sample count. Do not equate a passing marker overlay with correct lip motion.

Run isolated tracking and isolated rendering tests for two minutes each. Run combined live camera/audio/render/recording for ten minutes, followed by thirty-minute stress. Exercise rates 30/1 and 30000/1001 only if advertised. Test tracking loss/recovery, input discontinuity, disk pressure, window focus/display changes, and controlled avatar rebind. Optional modes have separate results.

Count presentation slots, source/pose/render IDs when exposed, capture/tracking/render drops, encoder repeats, audio under/overruns, queue age/depth, latency percentiles, drift correction, memory/swap and recording sizes. Inspect decoded output and representative frames rather than relying on metadata alone. Retain the fixture, configuration, logs and result summary; mark a fixture unrepresentative if live behavior differs.

Browser tests must run visibly (`headless: false`) and save `.webm` recordings for successes and failures in a unique run directory under `/Users/neuronz/LearnReact/test-recordings`, per the standing workspace preference. Product recordings follow the explicit runtime recording policy instead.

## 16. Delivery milestones

| Milestone | Exit criterion |
| --- | --- |
| Foundation | Draft schemas/OpenAPI, configuration, local auth, immutable revisions, mock session/recording state and resource-lock tests. Mock mode visibly labeled. |
| Feasibility | PLATFORM, CAPTURE, FACE, EGRESS, SYNC and DISPLAY decisions recorded; production adapter scope selected. |
| Live vertical slice | One real avatar, passthrough audio, local preview, explicit recording, basic controls; ten-minute target run passes. |
| Recovery and release | SESSION, RECOVERY and RECORDING pass; thirty-minute stress, setup/operator docs and repeatable artifacts delivered. |
| Extensions | Second avatar import, audio-driven fallback, approved voice effects, browser media, streaming, virtual camera and packaging each gated separately. |

The previous six-week schedule is an estimate only. Re-estimate after frame egress and source permissions are proven, with named staffing, asset availability and integration scope. Prefer one complete media path over several partly working output adapters.

## 17. Supervision, privacy, and operational behavior

An Aqua user agent is a proposed deployment mode after interactive permission setup and worker implementation. Hold `caffeinate -i` or an equivalent owned sleep assertion only during active work; use display inhibition only if DISPLAY demonstrates it is necessary. Screen lock/display sleep do not establish logout survival. Document supported power/session conditions and stop cleanly when they fail.

Create owned process groups for spawned renderer/encoder helpers where applicable. Persist attempt/generation, process identity/start time, process-group ID and workspace before takeover can launch duplicates. SIGTERM then SIGKILL is the cancellation policy, with a total cleanup budget below the planned 30-second launchd timeout (initially 20 seconds plus reserve). Track owned helpers safely; never kill by executable name alone.

Because detached render groups can outlive a dead worker, reconcile surviving owned processes and files at restart before acquiring the renderer/device lock. Fence stale workers from state/artifact writes. A worker restart marks the session failed and recording interrupted; it never silently resumes camera/mic capture. A healthy renderer may remain warm between sessions, but session stop releases capture/recording resources; service shutdown tears down owned renderer processes.

Keep output tokens and consent/rights records private; redact logs. Start capture only on explicit action with permission. Enforce ownership for recordings and imports. Permit only registered media sources and configured artifact roots. Network input, external destinations and public deployment require separate policy, authentication, limits and transport testing. Public output carries visible synthetic-avatar labeling; metadata supplements it.

Retention and deletion operate only on service-owned artifacts and an explicit policy. A failed recording may contain recoverable private audio/video and receives the same access restrictions as a successful recording.

## 18. Release checklist

- [ ] Standalone repository and runtime with no CineEngine implementation dependency.
- [ ] Complete schemas/OpenAPI and explicit mock/real capability distinction.
- [ ] Exact platform, avatar/profile revisions, presets and media path pinned.
- [ ] CAPTURE and FACE pass with granted/revoked permissions and declared device owner.
- [ ] EGRESS and SYNC pass for the real render/encode/audio path.
- [ ] Advertised resolutions/rates, native versus upscaled status, colors, drops and latency documented.
- [ ] Final program recording consent, raw-capture opt-in, labels and ownership accurate.
- [ ] Basic operator controls work with actual metrics; missing embedded preview is clearly shown.
- [ ] SESSION, RECOVERY, DISPLAY and RECORDING outcomes recorded with limitations.
- [ ] Ten-minute combined and thirty-minute stress tests meet the selected acceptance profile.
- [ ] Low-space behavior, interrupted recording recovery, stale ownership and stop-during-start tested.
- [ ] Setup/operator/benchmark guides and evidence delivered; no invented readiness or performance.
- [ ] Optional features remain disabled unless their individual gates pass.

## 19. Implementation handoff and decision register

Before production media adapters, record: engine/toolchain selection; editor/packaged scope; capture executable and permissions; renderer-egress transport; encoder/color profile; audio clock/presentation mapping; supervision ownership; and acceptance profile. Unresolved choices remain explicitly unverified.

Implement the smallest independent coordinator with immutable configuration, complete contracts, single-session ownership, recording state, local authentication, explicit mocks, and basic operator controls. In parallel, an operator runs the real hardware experiments. Use recorded evidence to implement one complete live path. Add advanced UI, voice processing, network outputs, body tracking and asset exchange only after the baseline is verified.

Retain the two input plans as historical references and this document as a proposed consolidated successor. No implementation, repository creation, device access, installation, or deployment is performed by accepting the text of this plan alone.
