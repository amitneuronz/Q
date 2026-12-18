import json
import unreal

source = unreal.load_asset("/Game/Feasibility/Sequences/LS_MetaHumanIdle")
audio = unreal.load_asset("/Game/Feasibility/Audio/test")
if not source or not audio:
    raise RuntimeError("Missing idle sequence or imported dialogue sound")
existing = unreal.load_asset("/Game/Feasibility/Sequences/LS_MetaHumanDialogue")
if existing:
    sequence = existing
else:
    sequence = unreal.AssetToolsHelpers.get_asset_tools().duplicate_asset(
        "LS_MetaHumanDialogue", "/Game/Feasibility/Sequences", source)
if not sequence:
    raise RuntimeError("Could not duplicate idle sequence")
for track in list(sequence.find_tracks_by_type(unreal.MovieSceneAudioTrack)):
    if isinstance(track, unreal.MovieSceneAudioTrack):
        sequence.remove_master_track(track)
track = sequence.add_track(unreal.MovieSceneAudioTrack)
section = track.add_section()
section.set_sound(audio)
end_frame = int(round(float(audio.get_editor_property("duration")) * 24.0))
section.set_range(0, end_frame)
sequence.set_playback_end(max(sequence.get_playback_end(), end_frame))
unreal.EditorAssetLibrary.save_loaded_asset(sequence)
{"sequence": sequence.get_path_name(), "sound": audio.get_path_name(), "duration_seconds": float(audio.get_editor_property("duration")), "end_frame": end_frame}
