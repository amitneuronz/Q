"""Unreal Editor feasibility fixture: paired Epic idle clips, five seconds."""
import unreal

path = "/Game/Feasibility/Sequences/LS_MetaHumanIdle"
assert not unreal.EditorAssetLibrary.does_asset_exist(path), "Existing idle sequence preserved"
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
actor = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "TestActor")
camera = next(a for a in actors.get_all_level_actors() if a.get_actor_label() == "Camera_FirstMetaHuman")
sequence = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    "LS_MetaHumanIdle", "/Game/Feasibility/Sequences", unreal.LevelSequence, unreal.LevelSequenceFactoryNew()
)
assert sequence is not None
sequence.set_display_rate(unreal.FrameRate(numerator=24, denominator=1))
sequence.set_playback_start(0)
sequence.set_playback_end(120)
camera_binding = sequence.add_possessable(camera)
cut = sequence.add_track(unreal.MovieSceneCameraCutTrack).add_section()
cut.set_range(0, 120)
camera_id = unreal.MovieSceneObjectBindingID()
camera_id.set_editor_property("guid", camera_binding.get_id())
cut.set_camera_binding_id(camera_id)
actor_binding = sequence.add_possessable(actor)
components = {c.get_name(): c for c in actor.get_components_by_class(unreal.SkeletalMeshComponent)}
for part, suffix in [("Body", "b"), ("Face", "f")]:
    clip = unreal.EditorAssetLibrary.load_asset(
        "/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_" + suffix + "_idle"
    )
    assert clip is not None
    binding = sequence.add_possessable(components[part])
    binding.set_parent(actor_binding)
    section = binding.add_track(unreal.MovieSceneSkeletalAnimationTrack).add_section()
    section.set_range(0, 120)
    params = section.get_editor_property("params")
    params.set_editor_property("animation", clip)
    section.set_editor_property("params", params)
assert unreal.EditorAssetLibrary.save_loaded_asset(sequence, False)
{"sequence": sequence.get_path_name(), "frames": 120, "fps": 24, "paired_clips": True}
