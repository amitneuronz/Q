# First MetaHuman render

The first static MetaHuman render completed: 48 frames at 1920×1080, 24 fps,
encoded as a two-second H.264 MP4. The front-facing output is
`unreal/CineEngine3/Saved/MovieRenders/FirstMetaHuman/v002/FirstMetaHuman-1080p.mp4`.
All 48 consecutively numbered PNGs decoded successfully. FFprobe counted 48 video
frames at 24 fps and a duration of 2.000 seconds. The middle frame was visually
checked for the character and framing. This is a static A-pose in default underwear
with no hair, audio, facial performance, or body animation.

Epic sign-in, full rig generation, and texture acquisition completed. The earlier
automated rig request was rejected and did not run; later user-operated rigging
completed. The user explicitly approved Epic texture processing. At resume, the
texture sources were already present, so no further download was needed.

| Asset | Unreal path |
| --- | --- |
| Test character | `/Game/Feasibility/Characters/MHC_TestActor` |
| Assembled Blueprint | `/Game/Feasibility/Assembled/TestActor/TestActor/BP_TestActor` |
| Studio level | `/Game/Feasibility/Maps/L_FirstMetaHuman` |
| Camera sequence | `/Game/Feasibility/Sequences/LS_FirstMetaHuman` |
| Render preset | `/Game/Feasibility/Rendering/MRQ_FirstMetaHuman_1080p` |

Assembly produced 194 assets and a character Blueprint that compiled. The initial
assembly reported a link in the copied `CR_MetaHuman_HeadMovement_IK_Proc` control
rig and a skeleton binding mismatch in `AS_MetaHuman_ARKit_Mapping`. Those two
copied assets were subsequently reloaded, repaired/recompiled, rebound to the
project skeletons where needed, and saved. The follow-up idle render and runtime
probe verified body motion and body/face head alignment; dialogue and lip sync are
still unverified. See [idle-motion test](metahuman-idle-test.md).

The studio has a floor, three rectangular lights, and a full-body camera. The
character is placed at the origin and rotated toward the camera. Output version
v001 shows the back view; v002 corrects the orientation. Both used the in-editor
PIE executor. The two-second test does not pass the separate 240-frame CLI gate.
The service remains in mock mode.

Next work is resolving the copied rig/animation errors, checking an animated
performance, choosing hair and clothing, tuning exposure, and running the
240-frame render in a separate process.

The [scene preparation script](../scripts/unreal/prepare-first-render.py) ran in
the existing editor through its local MCP server. It preserves existing assets,
refuses to replace an unsaved map, and does not itself start a render or contact
rigging services. It is a feasibility fixture; the production bridge is pending.
Rerunning it intentionally stops at the existing asset check.

See [observed status](first-render-status.json) for evidence paths and
[compatibility gates](compatibility.md) for the remaining validation. The output
folder contains `verification.json` with the video metadata and SHA-256 hash.
