import unreal
p=unreal.load_asset('/Game/Feasibility/MP_TestDialogue.MP_TestDialogue')
sub=unreal.get_editor_subsystem(unreal.MetaHumanAnimatorScriptingSubsystem)
result=sub.export_performance_animation_sequence(p, {})
{"performance":p.get_path_name(),"result":str(result) if result else None,"path":result.get_editor_property('animation_sequence_path') if result else None,"face_exported":result.get_editor_property('face_exported') if result else None,"frames":result.get_editor_property('exported_frame_count') if result else None}
