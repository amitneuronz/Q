import unreal
s=unreal.load_asset('/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue')
items=[]
for b in s.get_bindings():
    items.append({'name':b.get_name(),'tracks':[t.get_class().get_name() for t in b.get_tracks()]})
{'bindings':items,'master_tracks':[t.get_class().get_name() for t in s.get_tracks()], 'playback': [s.get_playback_start(),s.get_playback_end()]}
