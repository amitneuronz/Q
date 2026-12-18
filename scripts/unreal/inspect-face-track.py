import unreal
s=unreal.load_asset('/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue')
b=next(x for x in s.get_bindings() if x.get_name()=='Face')
t=b.get_tracks()[0]
sec=t.get_sections()[0]
{'section':sec.get_class().get_name(),'props':[x for x in dir(sec) if 'param' in x.lower() or 'range' in x.lower()],'params':str(sec.get_editor_property('params'))}
