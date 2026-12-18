"""Render the idle fixture while sampling the actual PIE skeletal pose."""
import builtins
import json
from pathlib import Path
import time
import unreal

subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
assert not subsystem.is_rendering()
state = {"samples": [], "started": time.monotonic(), "seen_render": False}
destination = Path(unreal.Paths.project_saved_dir()) / "EnvironmentChecks/idle-runtime-bones.json"


def sample_tick(delta):
    rendering = subsystem.is_rendering()
    state["seen_render"] = state["seen_render"] or rendering
    if (state["seen_render"] and not rendering) or time.monotonic() - state["started"] > 90:
        destination.write_text(json.dumps({"samples": state["samples"], "render_ended": not rendering}, indent=2))
        return False
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
    if world is not None:
        actors = unreal.GameplayStatics.get_all_actors_of_class(world, unreal.Actor)
        actor = next((a for a in actors if a.get_actor_label() == "TestActor"), None)
        if actor is not None:
            values = {}
            for component in actor.get_components_by_class(unreal.SkeletalMeshComponent):
                names = ["head", "hand_l", "hand_r", "pelvis"] if component.get_name() == "Body" else ["head", "FACIAL_L_Eye", "FACIAL_R_Eye"]
                for bone in names:
                    if not component.does_socket_exist(bone):
                        continue
                    transform = component.get_socket_transform(bone, unreal.RelativeTransformSpace.RTS_WORLD)
                    p = transform.get_editor_property("translation")
                    q = transform.get_editor_property("rotation")
                    values[component.get_name() + ":" + bone] = {"translation": [p.x, p.y, p.z], "rotation": [q.x, q.y, q.z, q.w]}
            state["samples"].append(values)
    return True


builtins._q_idle_probe = unreal.register_ticker_callback(sample_tick)
queue = unreal.MoviePipelineQueue()
job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
job.set_editor_property("job_name", "MetaHumanIdleVerified")
job.set_editor_property("map", unreal.SoftObjectPath("/Game/Feasibility/Maps/L_FirstMetaHuman.L_FirstMetaHuman"))
job.set_editor_property("sequence", unreal.SoftObjectPath("/Game/Feasibility/Sequences/LS_MetaHumanIdle.LS_MetaHumanIdle"))
job.set_configuration(unreal.EditorAssetLibrary.load_asset("/Game/Feasibility/Rendering/MRQ_FirstMetaHuman_1080p"))
output = job.get_configuration().find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
output.set_editor_property("custom_end_frame", 120)
output.set_editor_property("output_directory", unreal.DirectoryPath(path="{project_dir}/Saved/MovieRenders/MetaHumanIdle/{version}/frames"))
executor = subsystem.render_queue_instance_with_executor(queue, unreal.MoviePipelinePIEExecutor)
{"render_started": True, "runtime_probe": str(destination)}
