# Target Mac compatibility gates

Status: preliminary toolchain and plugin startup observations recorded. Rendering
and MetaHuman feasibility gates remain pending.

Record the exact target hardware, macOS, Xcode, Unreal patch/build, MetaHuman and
plugin versions, asset revisions, render preset, commands, logs, and artifact paths.
For each gate record the operator, date, observed result, and go/no-go decision.

| Gate | Status | Evidence / decision |
| --- | --- | --- |
| Pinned toolchain and required plugins | Partial | UE 5.9.0 build 61469031, macOS 27.0.1, Xcode 27.3 build 27C47. Creator Core Data installed. All four required plugins mounted; Unreal Python exposed the Movie Render Queue, MetaHuman Character, and MetaHuman Performance classes. Post-install commandlet check on 2026-12-17 exited 0 without missing-content warnings; CineEngine3 launched afterward. Character and rendering validation pending. See [plugin check](plugin-setup-status.json) and [environment check](environment-status.json). |
| 240-frame MRQ CLI render with one actor | Pending | |
| 240-frame MRQ CLI render with three actors | Pending | |
| Package-built sequence and separate render process | Pending | |
| Locked screen and display sleep | Pending | |
| Keychain or token-file access in the launch agent | Pending | |
| Cancellation and helper process cleanup | Pending | |
| Worker death, orphan cleanup, and restart recovery | Pending | |
| 10-second offline face bake and selected fallback | Pending | |
| Compatible identity swap and body-motion retargeting | Pending | |
| Urdu/Arabic listening and lip-sync review | Pending | |
| Nastaliq, Arabic RTL, and Devanagari subtitle shaping | Pending | |

Unreal adapter implementation follows the applicable recorded feasibility gate.

The commandlet probes used `-nullrhi` and did not load a character or render frames.
The first probe reported missing Creator Core Data. After installation, the
second probe verified one nonempty texture synthesis model and seven nonempty body
texture assets, plus the required Python classes. It logged
`Q_METAHUMAN_CORE_DATA_OK` and no missing-content warnings. Validate character
creation and a real render before marking the toolchain/plugin gate passed.
Instructions and evidence paths are in [setup-macos.md](setup-macos.md).

The first static MetaHuman render completed in the editor: 48 PNGs, 1920×1080,
24 fps, encoded as a verified two-second H.264 MP4. Sign-in, rigging, textures,
Blueprint compilation, and placement completed. The two copied animation assets
initially reported a head-control-rig link error and an ARKit skeleton-binding
mismatch; both were repaired, recompiled/rebound, and saved. A subsequent five-
second idle render produced 120 verified frames at 1920×1080/24 fps, with runtime
body and face head alignment verified. See [first-render results](first-metahuman-render.md)
and the [idle-motion test](metahuman-idle-test.md). The 240-frame CLI gate remains pending.
