"""Run in Unreal Editor Python to prepare the first MetaHuman feasibility scene.

Creates a new level, camera-cut sequence, and PNG render preset. Character rigging,
assembly, placement, and rendering are separate steps. Existing assets and unsaved
maps are protected. This is a feasibility fixture, not the production render bridge.
"""

import unreal


MAP_PATH = "/Game/Feasibility/Maps/L_FirstMetaHuman"
SEQUENCE_PATH = "/Game/Feasibility/Sequences/LS_FirstMetaHuman"
PRESET_PATH = "/Game/Feasibility/Rendering/MRQ_FirstMetaHuman_1080p"
FRAME_COUNT = 48

for asset_path in (MAP_PATH, SEQUENCE_PATH, PRESET_PATH):
    if unreal.EditorAssetLibrary.does_asset_exist(asset_path):
        raise RuntimeError("Existing feasibility asset preserved: " + asset_path)

dirty_maps = unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()
if dirty_maps:
    raise RuntimeError("Save the current map before preparing the test scene.")

levels = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
assert levels.new_level(MAP_PATH), "Could not create the feasibility level"


def spawn(actor_class, label, position, rotation=(0, 0, 0)):
    actor = actors.spawn_actor_from_class(
        actor_class,
        unreal.Vector(x=position[0], y=position[1], z=position[2]),
        unreal.Rotator(pitch=rotation[0], yaw=rotation[1], roll=rotation[2]),
    )
    assert actor is not None, label
    actor.set_actor_label(label)
    return actor


floor = spawn(unreal.StaticMeshActor, "StudioFloor", (0, 0, -2))
mesh = unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Plane")
assert mesh is not None
assert floor.get_editor_property("static_mesh_component").set_static_mesh(mesh)
floor.set_actor_scale3d(unreal.Vector(x=20, y=20, z=1))

spawn(unreal.TargetPoint, "MetaHumanOrigin", (0, 0, 0))

for label, position, rotation, lumens, width in (
    ("KeyLight", (220, -180, 230), (-25, 140, 0), 5000, 150),
    ("FillLight", (180, 220, 160), (-12, -130, 0), 2500, 180),
    ("RimLight", (-160, -80, 230), (-32, 25, 0), 4000, 100),
):
    light = spawn(unreal.RectLight, label, position, rotation)
    component = light.get_editor_property("rect_light_component")
    component.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    component.set_editor_property("intensity", lumens)
    component.set_editor_property("source_width", width)
    component.set_editor_property("source_height", width)
    component.set_editor_property("attenuation_radius", 1800)
    await asyncio.sleep(0)

camera = spawn(unreal.CineCameraActor, "Camera_FirstMetaHuman", (420, 0, 95), (0, 180, 0))
camera_component = camera.get_cine_camera_component()
filmback = unreal.CameraFilmbackSettings()
filmback.set_editor_property("sensor_width", 36)
filmback.set_editor_property("sensor_height", 20.25)
camera_component.set_editor_property("filmback", filmback)
camera_component.set_editor_property("current_focal_length", 35)
camera_component.set_editor_property("current_aperture", 5.6)
focus = unreal.CameraFocusSettings()
focus.set_editor_property("focus_method", unreal.CameraFocusMethod.MANUAL)
focus.set_editor_property("manual_focus_distance", 420)
camera_component.set_editor_property("focus_settings", focus)

tools = unreal.AssetToolsHelpers.get_asset_tools()
sequence = tools.create_asset(
    "LS_FirstMetaHuman", "/Game/Feasibility/Sequences",
    unreal.LevelSequence, unreal.LevelSequenceFactoryNew(),
)
assert sequence is not None
sequence.set_display_rate(unreal.FrameRate(numerator=24, denominator=1))
sequence.set_playback_start(0)
sequence.set_playback_end(FRAME_COUNT)
binding = sequence.add_possessable(camera)
cuts = sequence.add_track(unreal.MovieSceneCameraCutTrack)
section = cuts.add_section()
section.set_range(0, FRAME_COUNT)
camera_id = unreal.MovieSceneObjectBindingID()
camera_id.set_editor_property("guid", binding.get_id())
section.set_camera_binding_id(camera_id)
assert unreal.EditorAssetLibrary.save_loaded_asset(sequence, False)

preset = tools.create_asset(
    "MRQ_FirstMetaHuman_1080p", "/Game/Feasibility/Rendering",
    unreal.MoviePipelinePrimaryConfig, unreal.MoviePipelinePrimaryConfigFactory(),
)
assert preset is not None
output = preset.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
output.set_editor_property("output_resolution", unreal.IntPoint(x=1920, y=1080))
output.set_editor_property("use_custom_frame_rate", True)
output.set_editor_property("output_frame_rate", unreal.FrameRate(numerator=24, denominator=1))
output.set_editor_property("use_custom_playback_range", True)
output.set_editor_property("custom_start_frame", 0)
output.set_editor_property("custom_end_frame", FRAME_COUNT)
output.set_editor_property("zero_pad_frame_numbers", 6)
output.set_editor_property("file_name_format", "frame_{frame_number_rel}")
output.set_editor_property("output_directory", unreal.DirectoryPath(path="{project_dir}/Saved/MovieRenders/FirstMetaHuman/{version}/frames"))
output.set_editor_property("auto_version", True)
output.set_editor_property("override_existing_output", False)
preset.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPassBase)
preset.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_PNG)
aa = preset.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting)
aa.set_editor_property("spatial_sample_count", 1)
aa.set_editor_property("temporal_sample_count", 1)
aa.set_editor_property("engine_warm_up_count", 32)
aa.set_editor_property("render_warm_up_count", 8)
assert unreal.EditorAssetLibrary.save_loaded_asset(preset, False)

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert unreal.EditorLoadingAndSavingUtils.save_map(world, MAP_PATH)

{
    "map": MAP_PATH,
    "sequence": SEQUENCE_PATH,
    "preset": PRESET_PATH,
    "frames": FRAME_COUNT,
    "fps": 24,
    "resolution": [1920, 1080],
    "character_placed": False,
    "render_started": False,
}
