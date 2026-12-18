import unreal
names = [n for n in dir(unreal) if "MetaHuman" in n or "Performance" in n or "Audio" in n]
classes = {}
for n in names:
    try:
        obj = getattr(unreal, n)
        if isinstance(obj, type):
            classes[n] = [m for m in dir(obj) if any(k in m.lower() for k in ("process", "audio", "input", "export", "mesh", "sequence", "animation", "target"))]
    except Exception:
        pass
for n in ["MetaHumanPerformance", "MetaHumanPerformanceFactoryNew", "MetaHumanPerformanceExportUtils", "MetaHumanAnimatorScriptingSubsystem", "MetaHumanSpeechToPerformance", "MetaHumanPerformanceParams", "MetaHumanPerformanceAudioParams"]:
    if hasattr(unreal, n):
        try:
            classes[n] = [m for m in dir(getattr(unreal, n)) if not m.startswith("_")]
        except Exception:
            pass
{"classes": classes}
