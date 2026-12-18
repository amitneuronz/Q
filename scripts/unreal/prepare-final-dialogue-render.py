import unreal

sequence = unreal.load_asset('/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue')
face_anim = unreal.load_asset('/Game/Feasibility/AS_MP_TestDialogue.AS_MP_TestDialogue')
if not sequence or not face_anim:
    raise RuntimeError('Missing dialogue sequence or generated face animation')
face_binding = next(b for b in sequence.get_bindings() if b.get_name() == 'Face')
track = next(t for t in face_binding.get_tracks() if isinstance(t, unreal.MovieSceneSkeletalAnimationTrack))
section = track.get_sections()[0]
params = section.get_editor_property('params')
params.set_editor_property('animation', face_anim)
section.set_editor_property('params', params)
section.set_range(0, 130)
sequence.set_playback_end(130)
unreal.EditorAssetLibrary.save_loaded_asset(sequence)
subsystem = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem)
assert not subsystem.is_rendering()
queue = unreal.MoviePipelineQueue()
job = queue.allocate_new_job(unreal.MoviePipelineExecutorJob)
job.set_editor_property('job_name', 'MetaHumanDialogueFinal')
job.set_editor_property('map', unreal.SoftObjectPath('/Game/Feasibility/Maps/L_FirstMetaHuman.L_FirstMetaHuman'))
job.set_editor_property('sequence', unreal.SoftObjectPath('/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue'))
job.set_configuration(unreal.EditorAssetLibrary.load_asset('/Game/Feasibility/Rendering/MRQ_FirstMetaHuman_1080p'))
output = job.get_configuration().find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting)
output.set_editor_property('custom_end_frame', 130)
output.set_editor_property('output_directory', unreal.DirectoryPath(path='{project_dir}/Saved/MovieRenders/MetaHumanDialogueFinal/{version}/frames'))
executor = subsystem.render_queue_instance_with_executor(queue, unreal.MoviePipelinePIEExecutor)
{'sequence': sequence.get_path_name(), 'face_animation': face_anim.get_path_name(), 'render_started': True}
