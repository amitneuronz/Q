import unreal
names = [
    (unreal.MetaHumanAnimatorScriptingSubsystem, "generate_animation_from_audio"),
    (unreal.MetaHumanAnimatorScriptingSubsystem, "process_performance"),
    (unreal.MetaHumanAnimatorScriptingSubsystem, "export_performance_animation_sequence"),
    (unreal.MetaHumanPerformance, "start_pipeline"),
    (unreal.MetaHumanPerformance, "export_animation"),
    (unreal.MetaHumanPerformanceExportUtils, "export_level_sequence"),
]
out = {f"{c.__name__}.{n}": str(getattr(c, n).__doc__) for c, n in names}
out["output_location"] = [m for m in dir(unreal.MetaHumanAnimatorOutputLocation) if not m.startswith("_")]
out["output_location_doc"] = str(unreal.MetaHumanAnimatorOutputLocation.__doc__)
out["async_result"] = [m for m in dir(unreal.MetaHumanPerformanceProcessingAsyncResult) if not m.startswith("_")]
out["level_settings"] = [m for m in dir(unreal.MetaHumanPerformanceExportLevelSequenceSettings) if not m.startswith("_")]
out
