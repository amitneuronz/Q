import unreal
p=unreal.load_asset('/Game/Feasibility/MP_TestDialogue.MP_TestDialogue')
bp_class=unreal.load_asset('/Game/Feasibility/Assembled/TestActor/TestActor/BP_TestActor.BP_TestActor')
if not p or not bp_class:
    raise RuntimeError(f'missing performance={bool(p)} blueprint_class={bool(bp_class)}')
settings=unreal.MetaHumanPerformanceExportLevelSequenceSettings()
settings.set_editor_property('asset_name','LS_MetaHumanDialogueSolved')
settings.set_editor_property('package_path','/Game/Feasibility')
settings.set_editor_property('target_meta_human_class',bp_class)
settings.set_editor_property('export_audio_track',True)
settings.set_editor_property('export_control_rig_track',True)
settings.set_editor_property('enable_meta_human_head_movement',True)
settings.set_editor_property('show_export_dialog',False)
seq=unreal.MetaHumanPerformanceExportUtils.export_level_sequence(p,settings)
if not seq: raise RuntimeError('export returned None')
unreal.EditorAssetLibrary.save_loaded_asset(seq)
{'sequence':seq.get_path_name(),'target_class':bp_class.get_path_name(),'bindings':len(seq.get_bindings()),'master_tracks':len(seq.get_tracks())}
