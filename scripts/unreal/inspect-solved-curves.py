import unreal
p=unreal.load_asset('/Game/Feasibility/MP_TestDialogue.MP_TestDialogue')
sub=unreal.get_editor_subsystem(unreal.MetaHumanAnimatorScriptingSubsystem)
names=sub.get_animation_curve_names(p)
{'count':len(names),'names':[str(x) for x in names[:30]]}
