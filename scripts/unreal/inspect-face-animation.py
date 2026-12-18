import unreal
a=unreal.load_asset('/Game/Feasibility/AS_MP_TestDialogue.AS_MP_TestDialogue')
s=unreal.load_asset('/Game/Feasibility/Sequences/LS_MetaHumanDialogue.LS_MetaHumanDialogue')
b=next(x for x in s.get_bindings() if x.get_name()=='Face')
tr=next(t for t in b.get_tracks() if isinstance(t,unreal.MovieSceneSkeletalAnimationTrack))
sec=tr.get_sections()[0]
p=sec.get_editor_property('params')
curves=[]
for fn in ['get_curve_names','get_float_curve_names','get_anim_curve_names']:
    if hasattr(a,fn):
        try: curves=list(getattr(a,fn)()); break
        except Exception: pass
{'anim':a.get_path_name(),'sequence_length':float(a.get_editor_property('sequence_length')),'curve_count':len(curves),'curves':[str(x) for x in curves[:20]],'anim_methods':[x for x in dir(a) if 'curve' in x.lower() or 'track' in x.lower()],'section_animation':p.get_editor_property('animation').get_path_name() if p.get_editor_property('animation') else None}
