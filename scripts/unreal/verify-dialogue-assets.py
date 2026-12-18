import unreal
p=unreal.load_asset('/Game/Feasibility/MP_TestDialogue.MP_TestDialogue')
a=unreal.load_asset('/Game/Feasibility/AS_MP_TestDialogue.AS_MP_TestDialogue')
s=unreal.load_asset('/Game/Feasibility/LS_MP_TestDialogue.LS_MP_TestDialogue')
{"performance_contains":p.contains_animation_data(),"processed_frames":p.get_number_of_processed_frames(),"can_export":p.can_export_animation(),"anim":a.get_path_name() if a else None,"anim_length":float(a.get_editor_property('sequence_length')) if a else None,"sequence":s.get_path_name() if s else None,"bindings":len(s.get_bindings()) if s else None,"master_tracks":len(s.get_tracks()) if s else None}
