import unreal
[(p, unreal.load_asset(p).get_class().get_name() if unreal.load_asset(p) else None) for p in unreal.EditorAssetLibrary.list_assets("/Game/Feasibility", recursive=True, include_folder=False) if "TestDialogue" in p]
