import unreal
seq = unreal.load_asset("/Game/Feasibility/Sequences/LS_MetaHumanIdle")
[x for x in dir(seq) if "track" in x.lower() or "master" in x.lower()]
