import unreal
[(p, unreal.load_asset(p).get_class().get_name() if unreal.load_asset(p) else None) for p in ['/Game/Feasibility/Assembled/TestActor/TestActor/BP_TestActor.BP_TestActor','/Game/Feasibility/Characters/MHC_TestActor.MHC_TestActor']]
