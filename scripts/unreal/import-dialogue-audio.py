import json
import unreal

source = "/Users/neuronz/LearnReact/Q/unreal/CineEngine3/Content/Feasibility/Audio/test.wav"
task = unreal.AssetImportTask()
task.set_editor_property("filename", source)
task.set_editor_property("destination_path", "/Game/Feasibility/Audio")
task.set_editor_property("automated", True)
task.set_editor_property("save", True)
task.set_editor_property("replace_existing", True)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
paths = list(task.get_editor_property("imported_object_paths") or [])
sound = unreal.load_asset("/Game/Feasibility/Audio/test")
result = {"source": source, "imported_object_paths": paths, "sound": sound.get_path_name() if sound else None}
if sound:
    result["duration_seconds"] = float(sound.get_editor_property("duration"))
result
