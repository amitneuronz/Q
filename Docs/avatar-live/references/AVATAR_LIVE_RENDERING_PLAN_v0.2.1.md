# Avatar Live — Real-Time 1080p Avatar Rendering Service

**Document:** Greenfield implementation specification  
**Suggested repository:** `avatar-live-service`  
**Version:** 0.2.1 (updated: fixed loopback URL, restored full section structure, aligned with CineEngine 3 v0.3.1-r3)  
**Primary workstation:** Apple M5 Max, 64 GB unified memory  
**Target:** One active photorealistic digital character, live 1080p video and audio input, 1080p30 output  

### Changes from 0.1 / 0.2

- Split execution into **Track A** (human operator running Week 1 M5 Max hardware spikes into `docs/compatibility.md`) and **Track B** (coding agent building contracts, API, watchdog, and explicit mock backend with zero Unreal-specific code before Gate 0). §1, §16, §19.
- Fixed control-plane base URL typo to `http://127.0.0.1:8090/api/v1` and enforced mandatory local API security: per-install bearer token (macOS Keychain with non-interactive ACL plus `0600` fallback file at `~/Library/Application Support/AvatarLive/api-bearer-token`), `Host` check, studio-only CORS, and `Origin` validation. §11, §17.
- Added `Aqua` `launchd` user-agent policy under `/usr/bin/caffeinate -i` (30 s `ExitTimeOut`) so idle sleep is inhibited while allowing the screen to shut off, switching to `-di` only if Spike A3 proves Unreal requires an awake display. §3, §17.
- Standardized POSIX process-group cleanup (`start_new_session=True`, `SIGTERM` -> `SIGKILL`, tracked child helper PIDs including `ShaderCompileWorker` and `CrashReportClient`). §3, §17.
- Adopted rational `fps` (`{"num": 30, "den": 1}` or `{"num": 30000, "den": 1001}`), UUID `session_id` and `recording_id` paired with `slug`, `idempotency_key` on start/recording calls, and structured `failure_kind` codes. §8, §11.
- Aligned asset metadata with the CineEngine 3 v0.3.1 manifest envelope (`schema_version`, `id`, `revision`, `rig_profile`, `retarget_profile`, `face_profile`, `default_voices`, `status`, `license_record`), allowing `avatar.*` or `actor.*` IDs. §8.
- Added pre-recording disk preflight (`failure_kind: "disk"`), service-owned temp cleanup, and Week 1 frame-egress + clap/flash A/V sync gates. §10, §15.

## 1. Objective, scope, and parallel tracks

Build a standalone, local-first real-time virtual presenter service. A camera and microphone (or an authorized incoming media stream) drive a reusable rigged 3D character at interactive speed, synchronizing lips, expressions, and head/upper-body movement for live preview, timestamped recording, or authorized streaming.

Use an original fictional avatar or a rights-cleared digital character. Respect performer consent and voice/likeness rights, and clearly label synthetic avatar output in public/live use.

`avatar-live-service` is **completely independent of `cineengine3-service`** (separate repo, port `8090`, `AVATAR_*` env vars, runtime tree `~/Library/Application Support/AvatarLive/`). Both services share only the documented asset manifest envelope.

- **Track A (human operator on the M5 Max):** Epic/MetaHuman setup, Live Link camera/mic verification, frame-egress path to VideoToolbox H.264, `caffeinate -i` display-off check, `0600` token read test, process-group teardown test, and clap/flash A/V sync measurement recorded in `docs/compatibility.md`.
- **Track B (coding agent):** Repository scaffold, Draft 2020-12 schemas (`avatar.schema.json`, `session.schema.json`, `recording.schema.json`), Pydantic v2 validators, auth middleware, session state machine, POSIX process-group watchdog, and explicit mock backend. No Unreal-specific implementation until Gate 0 passes.

## 2. Recommended approach

Use a prebuilt rigged MetaHuman character and render the 3D scene in real time. Input video supplies performance data rather than final pixels, preserving identity, clothing, camera, and lighting across frames. Do not use Movie Render Queue (MRQ) with high temporal sampling or path tracing in the live pipeline.

## 3. Runtime architecture & daemon policy

1. **Control plane (`http://127.0.0.1:8090/api/v1`):** FastAPI service managing sessions, device discovery, catalog revisions, health, and metrics. Never transports raw media over JSON.
2. **Capture and audio plane:** Bounded queues with monotonic session timestamps and 48 kHz PCM working audio. Microphone passthrough is the MVP baseline; opt-in streaming voice adapters carry per-locale status (`unverified`, `listening_test_passed`, `recorded_only`).
3. **Rendering plane:** Persistent Unreal Engine 5 process hosting one active MetaHuman with real-time lighting, hair cards, and calibrated camera.
4. **Output plane:** Local preview and VideoToolbox H.264 recording first; local browser transport and authorized WebRTC/RTMP later after verification.
5. **Daemon and watchdog policy:** Run `com.avatarlive.worker` inside the user's `Aqua` login session via `/usr/bin/caffeinate -i` so system idle sleep stays inhibited while allowing display shutoff (switch `-i` to `-di` only if Week 1 testing shows Unreal requires an awake display). Spawn every Unreal and encoder subprocess with `start_new_session=True`, track child helper PIDs (`ShaderCompileWorker`, `CrashReportClient`), and escalate `SIGTERM` -> `SIGKILL` across the process group within the 30 s `ExitTimeOut`.

## 4. Target hardware & compatibility

- **Primary workstation:** Apple M5 Max (18-core CPU, 40-core GPU), 64 GB unified memory, 2 TB SSD preferred, 1080p30 camera (or `30000/1001` webcam), USB mic/interface, headphones.
- Pin exact Unreal Engine, MetaHuman, macOS, Xcode, Python, Node, and FFmpeg versions in `docs/compatibility.md`. Treat markerless body capture (Windows-only), hardware ray tracing, Nanite, Pixel Streaming, and strand hair as opt-in until verified on the target Mac.

## 5. Performance objectives

| Metric | Target (unmeasured until Gate 0) |
|---|---|
| Output format | 1920x1080 at `30/1` or `30000/1001` FPS (33.33 ms interval) |
| Sustained cadence | >= 29 effective FPS over a 10-minute representative run |
| Glass-to-glass video delay | 150-300 ms or lower locally |
| A/V synchronization | Within one output-frame interval (<= 33.33 ms) in steady state |
| Continuous stress | 30-minute run without crashes, unbounded queues, or heavy swap |

## 6. Input, timestamps, and bounded queues

Assign monotonically increasing session timestamps derived from device clocks or media PTS. Under overload, drop stale video frames rather than growing latency, report drops explicitly, and detect audio underruns/overruns immediately. Require explicit OS device permissions and operator start before opening camera or microphone devices.

## 7. Shared asset manifest envelope (`contracts/avatar.schema.json`)

Both `avatar-live-service` and `cineengine3-service` share the same core manifest envelope while remaining separate repositories:

```json
{
  "schema_version": "1.0",
  "id": "avatar.original_presenter",
  "revision": 1,
  "display_name": "Original Presenter",
  "rig_family": "metahuman",
  "asset_ref": "/Game/Avatars/Presenter/BP_Presenter.BP_Presenter_C",
  "rig_profile": "metahuman_standard_v1",
  "retarget_profile": "presenter_body_v1",
  "face_profile": "metahuman_face_v1",
  "default_voices": {
    "en": "voice.presenter.en"
  },
  "default_environment": "env.neutral_studio",
  "status": "unverified",
  "license_record": "license.original_presenter"
}
```

Allow `avatar.*` or `actor.*` IDs during validation. Enforce single facial-channel ownership (camera face tracking and audio-driven face mode are mutually exclusive). Fall back to a clearly indicated neutral/idle avatar when tracking confidence drops; never expose the raw camera feed automatically.

## 8. Live audio subsystem

Normalize working audio to 48 kHz PCM with non-blocking callbacks and microphone passthrough as baseline. Any opt-in character voice adapter must report measured latency, support explicit bypass, carry documented rights/consent, and expose per-locale status (`unverified`, `listening_test_passed`, `recorded_only`). Do not record raw camera or audio unless explicitly enabled by the operator.

## 9. Output, recording, and disk preflight

Deliver in order: (1) local preview + VideoToolbox H.264 MP4 recording with AAC audio and optional 48 kHz WAV; (2) verified local browser preview; (3) authorized WebRTC/RTMP or OS virtual camera. Before starting any recording, run disk preflight (`estimated_bytes_per_min * cap_minutes + headroom`) and refuse with `failure_kind: "disk"` when free SSD space is insufficient. Clean only service-owned temporary files. Include synthetic-avatar labeling in metadata and public output.

## 10. Control API, auth, and session lifecycle

Base URL: `http://127.0.0.1:8090/api/v1`. Require a per-install bearer token on every request (macOS Keychain with non-interactive ACL, or `0600` file fallback at `~/Library/Application Support/AvatarLive/api-bearer-token`), validate `Host`, restrict CORS to the local Studio origin, and reject mismatched `Origin` headers. Require `idempotency_key` on `POST /sessions/{id}/start` and `POST /sessions/{id}/recordings`.

| Method | Route | Purpose |
|---|---|---|
| GET | /health | Liveness |
| GET | /ready | Renderer, device, storage, and dependency readiness |
| GET | /capabilities | Verified capture, output, tracking, and audio modes |
| GET | /devices | Approved camera/mic devices and rational FPS modes |
| GET / POST | /avatars | List or register staged, rights-cleared avatar manifests |
| POST | /sessions | Create draft session configuration (UUID `session_id` + `slug`) |
| GET / PATCH | /sessions/{id} | Read or update permitted settings |
| POST | /sessions/{id}/start | Start session (`idempotency_key` required) |
| POST | /sessions/{id}/stop | Stop capture/render and tear down owned process groups |
| POST | /sessions/{id}/recordings | Start explicit local recording (`idempotency_key` + disk preflight) |
| POST | /sessions/{id}/recordings/{recording_id}/stop | Stop and finalize recording |
| GET | /sessions/{id}/metrics | FPS, latency percentiles, drops, queue depth, memory pressure |
| GET | /sessions/{id}/events | Status and metrics SSE stream |
| GET | /recordings/{id} | Verified recording metadata and authorized artifact access |

```text
draft -> validating -> loading -> ready -> running -> stopping -> stopped
                         |         |        |
                         +---------+--------+-> failed
running -> degraded -> running (when recovered)
failure_kind: validation | dependency | permission | device_lost | timeout | renderer_crash | verification | disk | internal
```

## 11. Environment variables (`.env.example`)

```dotenv
AVATAR_HOST=127.0.0.1
AVATAR_PORT=8090
AVATAR_DATA_DIR=
AVATAR_TOKEN_FILE=
AVATAR_KEYCHAIN_SERVICE=com.avatarlive.local-api
AVATAR_UNREAL_PROJECT=
AVATAR_UNREAL_EXECUTABLE=
AVATAR_RENDER_BACKEND=unreal
AVATAR_MAX_SESSIONS=1
AVATAR_MAX_ACTIVE_AVATARS=1
AVATAR_EXTERNAL_STREAMING_ENABLED=false
AVATAR_RAW_CAPTURE_RECORDING_ENABLED=false
AVATAR_AUDIO_EFFECTS=disabled
```

## 12. Week 1 Track A gates & phased milestones

| Phase | Scope | Exit Criterion |
|---|---|---|
| Week 1 (Gate 0) | Track A spikes on M5 Max; Track B schemas, validators, auth, watchdog, mock backend | Written go/no-go in `docs/compatibility.md`: Live Link camera/mic, 1080p30 frame egress to VideoToolbox H.264, `caffeinate -i` display-off check, `0600` token read, process-group kill with zero leftover helper PIDs, and 2-minute clap/flash A/V sync <= 1 frame |
| Week 2 | FastAPI service, catalog, session lifecycle, token auth, mock adapter | Contract and unit tests pass without Unreal; clean shutdown verified |
| Week 3 | Stable rendering, timing, disk preflight, and local recording | Verified 1080p30 MP4 recording and measured A/V sync |
| Week 4 | React + TypeScript + Vite Studio dashboard | Real metrics, calibration, device/audio controls, visible synthetic-avatar label |
| Week 5 | Optimization, tracking-loss idle fallback, optional voice adapter | 10-minute benchmark >= 29 effective FPS; opt-in adapters measured or disabled |
| Week 6 | Sustained testing and documentation | 30-minute stress test without crashes or unbounded queues |
