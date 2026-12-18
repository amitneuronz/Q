# Avatar Live — Real-Time 1080p Avatar Rendering Service

**Document:** Greenfield implementation specification  
**Suggested repository:** `avatar-live-service`  
**Version:** 0.1 (proposed)  
**Primary workstation:** Apple M5 Max, 64 GB unified memory  
**Target:** One active photorealistic digital character, live 1080p video and audio input, 1080p30 output

## 1. Objective and scope

Build a standalone, local-first real-time virtual presenter service. A camera and microphone (or an authorized incoming media stream) drive a reusable rigged 3D character. Render the character at interactive speed, synchronize its lips, expressions and head/upper-body movement with the performance, and output synchronized audio and video for live preview, recording or streaming.

Use an original fictional avatar or a rights-cleared digital character. Respect performer consent and voice/likeness rights. Clearly disclose synthetic avatar output in public/live use; the service is for virtual presentation, entertainment and production, not impersonating real people.

This is **separate from the CineEngine 3 offline animation service**. No dependency on the other repository's source code, render queue, database, or UI. Both services may eventually share a documented, versioned asset manifest format. The live service must be independently installable, runnable and testable.

### MVP requirements

- One active avatar at a time; reusable catalog of selectable avatar profiles.
- One 1920×1080, 30 FPS camera or validated media input, with microphone/PCM audio.
- Photorealistic head-and-shoulders or upper-body view using a rigged MetaHuman character.
- Live face and head tracking, visible speech articulation, blinking and natural idle behavior.
- Original microphone audio passthrough as the reliable baseline; optional character-style voice effects or approved local streaming voice conversion as a separate adapter after the baseline passes.
- Stable, synchronized 1920×1080, 30 FPS output at reasonable latency.
- Local preview and timestamped recording; browser preview/streaming as verified extensions.
- Operator UI for character selection, camera/microphone selection, calibration, lighting/background, audio monitor, health and start/stop.
- All actual Mac compatibility, tracking quality, latency and throughput claims must be measured. Do not silently substitute mock output for a real avatar.

### Explicitly outside the first release

Multi-avatar scenes, arbitrary real-person identity replacement, uncontrolled face swapping, frame-by-frame diffusion generation, high-end full-body capture, native 4K60, cloud GPU orchestration, offline cinematic MRQ exports and avatar model training.

## 2. Recommended approach

Use a prebuilt rigged character and render the 3D scene in real time. The input video supplies performance data, not the final pixels. This preserves a stable character identity, customizable clothing, camera and lighting without generating a new identity from each input frame.

| Approach | Fit for this project |
|---|---|
| Real-time rigged MetaHuman | Preferred: reusable, controllable character and consistent geometry |
| Lightweight stylized 3D avatar | Useful performance fallback or development fixture, not premium visual target |
| Audio-driven avatar | Useful when camera tracking is unavailable; facial movement only, with authored idle animation |
| Full-image generative video | Research extension; not required to guarantee low-latency 1080p |
| Offline cinematic rendering | Separate CineEngine 3 workflow, not the live path |

Do not use Movie Render Queue with high temporal sampling or path tracing for the live video pipeline. Instead, use a calibrated real-time camera, stable frame pacing, and optimized rendering.

## 3. System architecture

```mermaid
flowchart TD
    Camera[1080p camera / approved source] --> Capture[Video capture and timebase]
    Mic[Microphone / approved audio] --> Audio[Audio capture and optional effects]
    Capture --> Track[MetaHuman Live Link face and head]
    Track --> Rig[Character facial rig / pose controller]
    Audio --> Sync[Timestamped audio and video sync]
    Audio --> FaceFallback[Optional audio-driven facial animation mode]
    FaceFallback --> Rig
    Rig --> Renderer[Unreal real-time avatar renderer]
    Renderer --> Frames[Timestamped 1080p frames]
    Frames --> Sync
    Sync --> Output[Output and hardware encoding]
    Output --> Preview[Local operator preview]
    Output --> Recorder[Recording]
    Output --> Stream[Optional authorized output stream]
    Studio[Local Studio UI] --> Service[Session and catalog API]
    Service --> Renderer
    Service --> Capture
    Service --> Audio
    Service --> Output
    Service --> Metrics[Health / latency / frame metrics]
```

### Runtime separation

1. **Control plane:** FastAPI or equivalent lightweight local service. Manages configuration, session state, catalog, device selection, health and metrics. Does not carry raw media through JSON or repeatedly spawn a renderer per frame.
2. **Capture and processing plane:** Native macOS capture and audio handling where needed, plus verified Unreal input integrations. Use bounded queues and timestamps; prefer direct local capture in Unreal for the initial proof of concept rather than redundant processes.
3. **Rendering plane:** An Unreal project with one loaded avatar, face tracking, animation blueprint/control rig and a real-time cinematic camera. Keep Unreal running while the operator changes settings.
4. **Output plane:** Local preview first, then a verified frame/audio transfer and hardware encoding pipeline. Browser streaming or virtual camera delivery is a separate milestone, not assumed available.
5. **Operator interface:** React/TypeScript application, served locally, controlling the service API. Show real status and explicit synthetic-avatar indicators.

Avoid excessive GPU contention between separate capture/inference processes and Unreal. For the first milestone, use Epic's recommended in-engine Live Link source where practical. Add custom native bridge components only when measurements justify them.

## 4. Technology and compatibility

| Layer | Proposed choice |
|---|---|
| Rendering and character assets | Unreal Engine 5 + MetaHuman |
| Real-time facial input | MetaHuman Animator / Live Link |
| Audio-only facial input | MetaHuman audio-driven Live Link source, verified separately |
| Upper-body input | Optional compatible pose adapter, or authored upper-body gestures |
| Capture extension | AVFoundation / platform capture APIs, Core Audio |
| Real-time rendering | Metal, optimized lighting, reduced hair/cloth cost |
| Encoding | VideoToolbox H.264; optional HEVC for recording |
| Audio | PCM working stream, optional low-latency character effects |
| Streaming | WebRTC or another validated local transport; RTMP for approved broadcast targets later |
| API and session coordinator | Python, FastAPI, typed contracts |
| UI | React + TypeScript + Vite |
| Development tests | pytest, UI tests, mock adapter, real Mac hardware integration tests |

Epic documents webcam/audio-driven real-time MetaHuman animation in Unreal Engine 5.6 or later on macOS and Windows. Verify selected engine/plugin versions, exact macOS/Xcode compatibility, character assembly, input devices and packaging behavior on the target hardware.

The MetaHuman markerless body motion-capture plugin is documented as Windows-only; do not assume it runs on the Mac. Full-body tracking must be implemented through a separately verified adapter if required. Do not mistake mono video facial capture for full-body tracking. Validate whether the desired Live Link path is supported in a packaged executable; an editor-hosted MVP is acceptable if clearly documented. A packaged service/preview worker is a later release gate.

Treat hardware ray tracing, Nanite, advanced shadows, Pixel Streaming and strand-based hair as optional features: support varies by Unreal version and Apple Silicon configuration. Use conventional geometry, software lighting, hair cards, stable shadows and simpler cloth as baseline where needed.

### Official references to recheck before implementation

- [MetaHuman real-time animation](https://dev.epicgames.com/documentation/en-us/metahuman/realtime-animation-for-metahumans-in-unreal-engine)
- [MetaHuman Animator](https://dev.epicgames.com/documentation/en-us/metahuman/metahuman-animator)
- [MetaHuman hardware requirements](https://dev.epicgames.com/documentation/metahuman/metahuman-hardware-requirements-in-unreal-engine)
- [MetaHuman audio source](https://dev.epicgames.com/documentation/en-us/metahuman/using-a-metahuman-audio-source)
- [Unreal macOS requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine)
- [Apple M5 Max 14-inch MacBook Pro specifications](https://support.apple.com/en-us/148301)

Pin the tested Unreal release, plugins, operating system, Xcode, Apple hardware configuration, app version and model revisions in `docs/compatibility.md`. Do not invent engine API calls or mark untested integrations as working.

## 5. Hardware requirements

### Target machine

| Component | Initial target |
|---|---|
| Computer | Apple M5 Max, 64 GB unified memory |
| CPU/GPU | 18-core CPU, 40-core GPU for the 64 GB M5 Max configuration described by Apple |
| Storage | 2 TB SSD preferred; measure actual free space needs; provision separate recording location |
| Video capture | 1080p30 webcam or authorized media input |
| Audio capture | USB microphone or compatible audio interface |
| Lighting | Soft frontal light, unobstructed face, consistent exposure |
| Audio monitoring | Headphones, to avoid microphone feedback |
| Encoding | Apple hardware video encoding where verified |

Apple lists a 40-core GPU M5 Max configuration with 64 GB unified memory and dedicated H.264/HEVC/ProRes media engines. Unified memory is shared by the OS, renderer, tracking, audio and media system; it is not 64 GB dedicated VRAM.

No separate GPU is needed to **begin development and benchmarking**. Do not claim 1080p30 or latency success until measured on this Mac.

An NVIDIA Windows workstation with a modern RTX-class GPU (e.g. 16–32 GB VRAM) and 64 GB system RAM is an optional alternative if desired Mac features or sustained performance prove unavailable. Do not procure extra hardware before the baseline benchmark identifies a genuine bottleneck.

## 6. Performance objectives

The minimum useful product is stable 1080p30, not maximal graphics settings. A 30 FPS frame interval is 33.33 ms. Tracking, animation and encoding may overlap, but they share resources, and actual per-frame throughput and mouth-to-ear latency must be assessed independently.

| Metric | Initial acceptance goal (unmeasured) |
|---|---|
| Output resolution | 1920×1080 |
| Target FPS | 30 |
| Frame interval | 33.33 ms |
| Output stability | At least 29 effective FPS on 10-minute representative run; report missed frames |
| Frame/render timing | Render critical path p95 within frame budget where practical |
| Local glass-to-glass video delay | Aim for 150–300 ms or lower |
| Microphone/audio delay | Measure separately; aim for comparable or lower latency |
| A/V synchronization | Aim for within one output-frame interval in steady state |
| Runtime stability | 30-minute continuous stress test without crash or unbounded queues |
| Memory | Low pressure, minimal swap; retain headroom for OS and encode |
| Track recovery | Safe fallback on tracking loss and recovery without large pose discontinuities |

### Illustrative latency allocation, not benchmark data

| Stage | Initial budget |
|---|---:|
| Capture buffering and timestamp | 0–33 ms |
| Facial tracking/pose processing | 15–35 ms |
| Character rendering | 16–33 ms |
| Frame transfer and hardware encoding | 10–30 ms |
| Local playback/synchronization buffers | 30–100 ms |
| Optional streaming audio effects/model | Measure individually; may add buffering |

Stages can run concurrently; do not sum independent branches naively. Align audio/video to a common presentation timeline. If optional voice treatment adds delay beyond agreed budget, use the lower-latency approved voice mode or bypass and notify the operator. Do not sacrifice audio/video synchronization silently.

### Quality presets

| Preset | Output | Intended optimization |
|---|---|---|
| draft | 720p30 | Basic lighting, faster preview, lower detail |
| live_1080p | 1080p30 | One avatar, optimized materials, hair cards, tested shadows |
| live_1080p_high | 1080p30 | Higher quality only if sustained performance passes |
| experimental_1080p60 | 1080p60 | Optional, requires measured 16.67 ms frame budget |

Expose internal render resolution separately from final output resolution. If upscaling is used, label it. Adaptive quality may lower internal resolution and secondary effects, but do not claim native 1080p if that is no longer being rendered. Record changes in the metrics and operator UI.

## 7. Input and timestamp handling

Use one synchronized logical session. Assign monotonically increasing media timestamps to audio blocks and video frames; define their origin and units explicitly. Capture timestamps must follow the actual device clock or validated media PTS; translate to the shared session timeline and handle drift. Detect discontinuities, disconnected devices and invalid stream metadata.

Support:

- Local webcam device, camera preview and format negotiation.
- Local microphone device, sample rate negotiation and gain meter.
- An approved file-backed test feed with exact input timestamps for repeatable benchmarking.
- Future authorized network input through a documented media transport, behind explicit access policy.

Start with native camera/mic capture via available Live Link facilities. Use capture bridge only if needed for output or synchronized file replay. Require camera/video and audio permissions using the platform's normal permission mechanism. Never access devices before operator start/approval.

Maintain bounded queues. Under overload, drop stale video work rather than grow latency indefinitely; retain accurate timestamps and report drops. Audio underruns or overruns must be detected; use appropriate buffering and controlled recovery, not unbounded audio queues. Degrade video detail if needed to preserve cadence. Stop or pause on persistent failure.

## 8. Avatar catalog and rendering

Keep an expandable catalog, with exactly one active character per session. MVP switching may occur between sessions or during a controlled pause, to allow preload and rig verification without hidden resource contention.

Avatar profile fields:

```json
{
  "schema_version": "1.0",
  "avatar_id": "avatar.original_presenter",
  "revision": 1,
  "display_name": "Original Presenter",
  "rig_family": "metahuman",
  "asset_ref": "registered.avatar.presenter",
  "face_profile": "registered.face.metahuman",
  "default_voice_style": "passthrough",
  "default_environment": "env.neutral_studio",
  "rights_ref": "rights.original_presenter",
  "status": "unverified"
}
```

The registered asset manifest resolves engine-local references only after validation. Do not hardcode a face identity in the application.

### Required rendering quality

- Realistic skin, eyes, teeth, hair and body proportions.
- Face capture mapped to the avatar rig using supported, validated mechanisms.
- Natural head orientation, blinking, mouth articulation, eye direction and expression blending; test with a representative performance.
- Stable appearance during motion; no large tracking jumps, unnatural clipping, or exaggerated facial distortion.
- Upper-body posture and authored listening/talking gestures; optionally add independently verified pose tracking.
- Neutral studio and configurable backgrounds, camera distance, focal length, exposure and lighting presets.
- A safe, clearly indicated neutral/idle avatar when tracking confidence drops; no automatic switch to revealing the raw camera feed.

Only one avatar rig mode should own a particular facial channel at a time. Camera and audio-driven tracking can be alternative modes; do not layer competing face solvers blindly. Preserve actual timestamps and avoid visual lag from excessive smoothing.

## 9. Live audio subsystem

Baseline: synchronized microphone audio passthrough, not text-to-speech. Use the same audio timeline for monitoring, recording and avatar lip motion.

- Choose audio device, gain, mute, optional noise reduction, monitoring and level meter.
- Normalize processing to a tested PCM format such as 48 kHz mono or stereo; resample with measured clock drift as needed.
- Use bounded low-latency processing blocks with no blocking disk/network operations in the audio callback.
- Support opt-in character-style voice effects or licensed/consented fictional voice profiles through a streaming adapter. Report measured delay and availability; bypass explicitly if the adapter is not ready.
- Keep the original performance timing; do not use an offline speech-to-text and text-to-speech loop as the baseline.
- Avoid feedback with headphones or a separately verified echo-cancellation strategy.
- Provide latency compensation for the slower branch, with a bounded buffer and clear operator warnings when target sync cannot be met.
- Do not store raw camera/audio by default. Recording requires an explicit operator action and shows a visible status.

For any voice adaptation use assets with documented rights, approved use, and a synthetic-output indication. Do not include an arbitrary identity-impersonation mode or a workflow for cloning an unconsenting person's voice. Use original/consented avatar performances.

## 10. Output, recording and media transport

Prioritize delivery methods in this order:

1. **MVP:** Unreal local viewport or validated renderer output, synchronized local audio monitor, local recording with verified output media.
2. **Next:** encoded local browser preview via a verified media path. Keep the control UI independent of rendering.
3. **Then:** authorized WebRTC/RTMP streaming, optional OS-supported virtual camera integration, if platform support and latency are proven.

Do not assume Pixel Streaming, GPU texture sharing or a virtual camera API are supported identically across macOS and Windows. Verify the actual transport before committing to it.

Use hardware H.264 encoding if verified, with low-latency settings and frame timebase preservation. Record 1080p30 MP4 with synchronized AAC audio, optional separate WAV, and session metadata. Store encoder mode, timestamp origin, dropped frames, latency metrics and avatar revisions. Check output with media probes and manual playback. Separate recording and preview quality where tested; never misrepresent dropped/repeated frames as measured native performance.

Public output should carry clear disclosure that it is a synthetic digital character; provide recording metadata and a visible default avatar label appropriate to the destination. Require explicit confirmation for external streaming; keep it local until enabled.

## 11. API contract and session lifecycle

Versioned control plane: `http://127.0.0.1:8090/api/v1`. Bind to localhost by default. Media flows through a negotiated capture/render/transport path, not the REST endpoints.

| Method | Route | Purpose |
|---|---|---|
| GET | /health | Liveness |
| GET | /ready | Renderer, device and dependency readiness |
| GET | /capabilities | Verified capture, output, tracking and audio modes |
| GET | /devices | Approved camera/mic devices and supported modes |
| GET | /avatars | Catalog and revisions |
| POST | /avatars | Register a staged, rights-cleared avatar manifest |
| POST | /sessions | Create draft configuration |
| GET | /sessions/{id} | Configuration, state, metrics |
| PATCH | /sessions/{id} | Update permitted settings; require restart if needed |
| POST | /sessions/{id}/start | Start with approved devices and selected avatar |
| POST | /sessions/{id}/stop | Stop media capture/rendering and flush owned output |
| POST | /sessions/{id}/recordings | Start explicit local recording |
| POST | /sessions/{id}/recordings/{recording_id}/stop | Stop and finalize recording |
| GET | /sessions/{id}/metrics | FPS, latency, tracking/queue health, resource pressure |
| GET | /sessions/{id}/events | Status/metrics SSE, if implemented |
| GET | /recordings/{id} | Verified recording metadata and authorized local artifact access |

Example session configuration:

```json
{
  "schema_version": "1.0",
  "avatar_id": "avatar.original_presenter",
  "avatar_revision": 1,
  "video_input": {
    "device_id": "registered.camera",
    "width": 1920,
    "height": 1080,
    "fps": 30
  },
  "audio_input": {
    "device_id": "registered.microphone",
    "sample_rate_hz": 48000
  },
  "performance_mode": "camera_face",
  "voice_style": "passthrough",
  "render_preset": "live_1080p",
  "environment_id": "env.neutral_studio",
  "output": {
    "width": 1920,
    "height": 1080,
    "fps": 30,
    "local_preview": true,
    "external_stream": false,
    "synthetic_avatar_label": true
  }
}
```

Session state machine:

```text
draft -> validating -> loading -> ready -> running -> stopping -> stopped
                         |         |        |
                         +---------+--------+-> failed
running -> degraded -> running (when recovered)
```

Return typed errors for unauthorized device use, unsupported formats, incompatible profiles, missing assets, and unavailable renderer. Enforce one active session and one avatar initially. Use API schemas, OpenAPI, stable IDs and structured logs. Start operations can acknowledge asynchronously while startup completes; report actual readiness before setting state to running.

## 12. Operator Studio frontend

Local browser control dashboard. A first-class UI, not merely a backend demo.

| Screen/panel | Required controls |
|---|---|
| Live monitor | Real output preview, input/output selector, explicit synthetic-avatar label, current FPS and latency |
| Character library | Avatar thumbnails, version/rights status, character selection, approved voice-style selection |
| Devices | Camera/mic selection, media format, permission status, microphone meter |
| Calibration | Face in frame, neutral pose, tracking state, reset, background and lighting |
| Performance | Confidence, frame drops, queue depth, A/V sync, memory pressure, quality preset |
| Audio | Gain, mute, test/monitor, approved effects, bypass and delay readouts |
| Output | Local recording, verified resolution/format, duration, external streaming opt-in later |
| Session controls | Start, stop, recovery/error messages, recording state and artifact access |

Implement actual controls with API responses. Do not show fabricated metrics or pretend a mock image is live footage. If the renderer cannot deliver an embedded preview yet, show a clearly labeled local Unreal viewport connection state and the available preview instructions. Provide accessible keyboard controls for start/stop and mute.

Suggested UI stack: React, TypeScript, Vite, generated OpenAPI client, minimal shared state, charts for actual metrics, SSE or polling for status. Do not block the first renderer milestone on UI polish.

## 13. Repository structure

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
│   ├── adapters/
│   │   ├── renderer/
│   │   ├── tracking/
│   │   ├── audio/
│   │   └── output/
│   ├── metrics/
│   └── persistence/
├── native/
│   └── macos/              # optional validated capture/encode bridge
├── unreal/
│   ├── AvatarLive.uproject # created after exact engine version is pinned
│   ├── Config/
│   ├── Content/
│   └── Plugins/
├── studio/
│   └── src/
├── contracts/
│   ├── avatar.schema.json
│   ├── session.schema.json
│   └── recording.schema.json
├── benchmarks/
├── examples/
├── scripts/
├── tests/
│   ├── unit/
│   ├── contract/
│   └── hardware/
└── docs/
    ├── compatibility.md
    ├── setup-macos.md
    ├── benchmark.md
    └── operator-guide.md
```

Keep runtime files in a configurable data root such as `~/Library/Application Support/AvatarLive/`. Exclude secrets, media recordings, cache, Unreal generated directories and non-redistributable assets from Git. Use Git LFS for permitted binary source assets only. Record exact licenses and import steps.

Example environment configuration:

```dotenv
AVATAR_HOST=127.0.0.1
AVATAR_PORT=8090
AVATAR_DATA_DIR=
AVATAR_UNREAL_PROJECT=
AVATAR_UNREAL_EXECUTABLE=
AVATAR_RENDER_BACKEND=unreal
AVATAR_MAX_SESSIONS=1
AVATAR_MAX_ACTIVE_AVATARS=1
AVATAR_EXTERNAL_STREAMING_ENABLED=false
AVATAR_RAW_CAPTURE_RECORDING_ENABLED=false
AVATAR_AUDIO_EFFECTS=disabled
```

Mock mode must be explicitly configured and clearly labeled. Do not make it a fallback for real capture/rendering.

## 14. Local setup and first proof of concept

1. Install Unreal Engine and Xcode versions compatible with the target Mac and selected MetaHuman release; obtain legitimate MetaHuman assets through documented workflows.
2. Assemble an original, rigged head-and-shoulders avatar, import it into a simple studio level and verify visual quality.
3. Enable the verified MetaHuman Live Link plugin and test the documented camera source in Unreal Editor.
4. Confirm real-time facial expressions and speech timing using a local microphone. Test audio-only facial mode separately.
5. Set a 30 FPS target and a real-time frame-quality profile. Confirm actual 1080p output through the chosen capture/encode path.
6. Capture preliminary metrics, inspect face quality and validate synchronization. Do not begin advanced integration until this works.
7. Initialize an independent repository, build a typed local service with documented adapter interfaces, then connect the verified Unreal control path.
8. Add local recordings, operator UI, metrics and failure recovery. Add remote/browser streaming and optional voice effects only after compatibility tests.

Start with ordinary development dependencies such as Python, Node, Git, FFmpeg and Xcode tooling. Use a pinned lockfile and native architecture; avoid Windows-only packages. Provide bootstrap and preflight commands after they are implemented and tested. The specification does not assert a working engine or downloaded assets.

## 15. Repeatable benchmark protocol

### Test matrix

| Test | Duration | Conditions |
|---|---:|---|
| Face tracking only | 2 min | Basic 1080p input, neutral and animated expressions |
| Rendering only | 2 min | Simulated rig motion, one avatar |
| Combined camera + audio + render | 10 min | Live dialogue, head turns, normal gestures |
| Audio-only facial mode | 2 min | Camera inactive, verified audio source |
| Recording/encoding | 10 min | 1080p30 recording, monitor audio/video |
| Sustained stress | 30 min | Representative lighting, continuous input, recording |
| Tracking/device loss | Repeated | Camera occlusion, mute/unplug, recovery |
| Optional voice effects | 5 min | Compare latency and sync to passthrough |
| Character swap | Repeated | Controlled stop/rebind/restart or verified pause swap |

Use the same authorized test recording and avatar revision across comparable runs. Measure cold startup, warm startup, actual output frames, unique frames, dropped/repeated frames, tracking update frequency, render/encode latency, clock drift, audio underruns, queue depth, memory pressure, swap, temperature/throttling where observable and recording size. Record GPU SKU, system versions, preset, internal/output resolution, background applications and power mode.

Use a visible timing stimulus and simultaneous audible click, or a comparable synchronized test signal, to measure glass-to-glass latency and A/V offset. Instrument internal timestamps separately. Report p50/p95 latency and worst-case behavior; report sustained performance rather than only peak FPS.

Acceptance: no crashes, no misleading synthetic output status, stable identity, natural expressions, usable lip sync, valid output file and documented quality/latency trade-offs. If performance misses goals, identify bottleneck and optimize before expanding scope: lighting/geometry/hair, render resolution, capture workload, transfer overhead, encoding or audio buffering.

## 16. Milestones and estimated schedule

| Phase | Scope | Exit criterion |
|---|---|---|
| Week 1 | Real Unreal/MetaHuman camera and mic proof of concept | One avatar responds live on target Mac; baseline metrics saved |
| Week 2 | Independent service, device/asset catalog, session contracts | Local API validates configurations, one session, clean shutdown |
| Week 3 | Stable rendering, timing and local recording | Verified 1080p30 recording and measured A/V sync |
| Week 4 | Operator Studio UI, calibration, monitoring | All basic controls work with actual renderer metrics |
| Week 5 | Optimization, optional approved voice effects, tracking recovery | 10-minute benchmark passes; optional features clearly labeled |
| Week 6 | Sustained testing, docs, optional preview/stream transport | 30-minute stress test, usable recording and reproducible setup |

This is a proposed schedule using existing MetaHuman assets. Actual duration depends on engine compatibility and capture/output integration complexity.

## 17. Security, privacy and operation

- Bind local by default. If exposed beyond localhost, implement authentication, authorization, TLS, trusted-origin configuration and limits before use.
- Require explicit device permission and session start; stop capture when stopped, failed or permission is revoked.
- Do not offer arbitrary shell commands, filesystem traversal, external media URLs or executable code through the control API. Resolve registered assets/devices and configure permitted outputs.
- Keep model/asset licenses and performer consent records. Clearly label outputs as synthetic avatars; avoid impersonation or deceptive deployment.
- No raw input recording unless separately approved; apply retention controls to all recordings and delete only service-owned data on explicit authorization.
- Keep secrets out of source and logs. Do not send camera or audio externally by default.
- Protect recording artifacts and external output destinations; external streaming must be deliberate.
- Monitor overload and failures, release camera/mic/encoder/renderer ownership correctly, and avoid stopping unrelated processes.

## 18. Acceptance checklist

- [ ] New repository is independent of CineEngine 3.
- [ ] Pinned Unreal/MetaHuman versions verified on M5 Max.
- [ ] One original photorealistic avatar reacts to permitted 1080p camera input.
- [ ] Live microphone audio is synchronized to facial performance.
- [ ] Output is actual 1920×1080 at target 30 FPS, with measured frame loss and documented internal resolution.
- [ ] Character catalog supports adding and selecting another compatible avatar without modifying renderer source.
- [ ] Preview, recording and start/stop work; device permission and recording indicators are accurate.
- [ ] Recorded audio/video has verified duration, resolution, cadence and sync.
- [ ] Latency, GPU/CPU behavior, queue health and memory pressure are measured and visible.
- [ ] Tracking loss, device disconnection and session cancellation recover or stop safely.
- [ ] Optional voice effects have rights-cleared assets and measured latency or remain disabled.
- [ ] 10-minute representative run and 30-minute sustained test completed on actual hardware.
- [ ] Tests, reproducible setup guide, known limitations and verified compatibility matrix delivered.
- [ ] No unverified feature is represented as working; mock results and synthetic output are clearly identified.

## 19. Initial coding-agent instruction

Create the new repository and implement the smallest independently runnable service, schema validation, avatar catalog, session states, explicit mock adapter and operator controls. In parallel with local manual setup, make the real one-avatar Unreal Live Link proof of concept the first hardware gate. Connect only validated engine APIs and document how to repeat the exact test. Do not spend time developing the full interface, voice model, live external streaming or integration with CineEngine 3 before a genuine synchronized 1080p output has been demonstrated and benchmarked.

