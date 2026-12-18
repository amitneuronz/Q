# MetaHuman idle-motion test

The repaired test character now renders a five-second idle sequence with body
and face animation tracks in the editor. The preferred output is
`unreal/CineEngine3/Saved/MovieRenders/MetaHumanIdle/v002/MetaHumanIdle-1080p.mp4`.

| Check | Result |
| --- | --- |
| Frames / rate | 120 at 24 fps (5.000 s) |
| Resolution / codec | 1920×1080 H.264 |
| PNG sequence | 120 consecutively numbered frames; full decode passed |
| Runtime sampling | 172 PIE samples captured during the render |
| Body motion | Head, hands, and pelvis translations changed over the sample window |
| Face attachment | Face head and body head transforms matched within 4×10⁻¹⁴ cm |
| Dialogue / lip sync | Not tested |

The original copied control-rig graph-link and ARKit skeleton-binding errors were
repaired by reloading each backed-up package, recompiling the control rig, adding
the compatible project skeletons where required, and saving the assets. Evidence
is in `unreal/CineEngine3/Saved/EnvironmentChecks/animation-repair-result.json`,
`idle-compatibility.json`, and `idle-runtime-bones.json`. The durable sequence and
runtime probe are `scripts/unreal/prepare-idle-render.py` and
`scripts/unreal/render-idle-probe.py`.

This is a feasibility render, not the production gate: the 240-frame CLI/separate
process checks, clothing/hair selection, audio, facial performance, and Urdu/
Arabic lip-sync review remain pending.
