import unreal

subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
assert not subsystem.is_rendering()
queue = unreal.MoviePipelineQueue()
job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
job.set_editor_property("job_name", "MetaHumanDialogueAudio")
job.set_editor_property("map", unreal.SoftObjectPath("/Game/Feasibility/Maps/L_FirstMetaHuman.L_FirstMetaHuman"))
job.set_editor_property("sequence", unreal.SoftObjectPath("/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue"))
job.set_configuration(unreal.EditorAssetLibrary.load_asset("/Game/Feasibility/Rendering/MRQ_FirstMetaHuman_1080p"))
output = job.get_configuration().find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
output.set_editor_property("custom_end_frame", 130)
output.set_editor_property("output_directory", unreal.DirectoryPath(path="{project_dir}/Saved/MovieRenders/MetaHumanDialogue/{version}/frames"))
executor = subsystem.render_queue_instance_with_executor(queue, unreal.MoviePipelinePIEExecutor)
{"render_started": True, "sequence": "/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue"}
