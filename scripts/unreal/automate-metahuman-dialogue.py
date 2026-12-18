import asyncio
import json
import unreal

def find_asset(suffix):
    for p in unreal.EditorAssetLibrary.list_assets("/Game/Feasibility", recursive=True, include_folder=False):
        if p.rstrip("/").endswith(suffix):
            return unreal.load_asset(p)
    return None

audio = unreal.load_asset("/Game/Feasibility/Audio/test.test") or unreal.load_asset("/Game/Feasibility/Audio/test")
performance = next((unreal.load_asset(p) for p in unreal.EditorAssetLibrary.list_assets("/Game/Feasibility", recursive=True, include_folder=False) if p.endswith("/MP_TestDialogue.MP_TestDialogue")), None)
face_mesh = unreal.load_asset("/Game/Feasibility/Assembled/Common/Face/SKM_Face")
if not audio or not performance:
    raise RuntimeError(f"missing audio={bool(audio)} performance={bool(performance)}")
performance.set_editor_property("audio", audio)
if face_mesh:
    performance.set_editor_property("visualization_object", face_mesh)
performance.set_editor_property("generate_blinks", True)
unreal.EditorAssetLibrary.save_loaded_asset(performance)
subsystem = unreal.get_editor_subsystem(unreal.MetaHumanAnimatorScriptingSubsystem)
if not performance.contains_animation_data():
    result = subsystem.process_performance(performance, {})
    for _ in range(1800):
        if result.is_complete():
            break
        await asyncio.sleep(0.1)
    if not result.is_complete():
        raise RuntimeError("facial solve timed out")
    if result.error:
        raise RuntimeError(str(result.error))
    solve = {"complete": True, "value": result.get_value_as_json_string(), "progress": result.get_progress()}
else:
    solve = {"complete": True, "reused_existing_animation": True}
settings = unreal.MetaHumanPerformanceExportLevelSequenceSettings()
settings.set_editor_property("export_audio_track", True)
settings.set_editor_property("export_camera", False)
settings.set_editor_property("export_control_rig_track", True)
settings.set_editor_property("export_transform_track", False)
seq = unreal.MetaHumanPerformanceExportUtils.export_level_sequence(performance, settings)
if not seq:
    raise RuntimeError("level sequence export returned None")
unreal.EditorAssetLibrary.save_loaded_asset(seq)
{"performance": performance.get_path_name(), "audio": audio.get_path_name(), "face_mesh": face_mesh.get_path_name() if face_mesh else None, "sequence": seq.get_path_name(), "solve": solve}
