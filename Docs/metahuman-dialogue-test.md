# MetaHuman dialogue test

`test.m4a` was found in the project and converted to a 48 kHz mono WAV for
Unreal import. It imported as `/Game/Feasibility/Audio/test.test` with a source
duration of 5.396 seconds. A copy of the idle sequence was created at
`/Game/Feasibility/Sequences/LS_MetaHumanDialogue` with an audio track.

The render produced 120 frames at 1920×1080/24 fps (the existing camera range is
five seconds). A review MP4 with the supplied audio is:
`unreal/CineEngine3/Saved/MovieRenders/MetaHumanDialogue/v001/MetaHumanDialogue-1080p-audio.mp4`.

MetaHuman Animator audio processing was then automated through Unreal Python.
The Performance contains 161 processed frames and exports the face animation
`/Game/Feasibility/AS_MP_TestDialogue` plus the Level Sequence
`/Game/Feasibility/LS_MP_TestDialogue`; see [automation result](metahuman-automation-result.json).
The exported facial animation still needs to be previewed/rendered on
`BP_TestActor` as the final visual verification.
