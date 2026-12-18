import unreal
p=unreal.load_asset('/Game/Feasibility/MP_TestDialogue.MP_TestDialogue')
{"path":p.get_path_name(),"input_type":str(p.get_editor_property('input_type')),"audio":p.get_editor_property('audio').get_path_name() if p.get_editor_property('audio') else None,"contains":p.contains_animation_data(),"frames":p.get_number_of_processed_frames(),"can_export":p.can_export_animation(),"status":str(p.get_editor_property('animation_data_status')) if 'animation_data_status' in [x for x in dir(p) if not x.startswith('_')] else None}
