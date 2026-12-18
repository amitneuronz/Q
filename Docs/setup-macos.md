# Q macOS environment

Python development setup is complete. Xcode 27.3 (build 27C47) is now installed and
selected at `/Applications/Xcode.app/Contents/Developer`. The macOS 27.3 SDK and Metal Toolchain 27C47 are installed; a
temporary Metal shader compiled successfully. UE 5.9.0 now has an executable
editor (mode 0755), and its verified path is configured in `.env`. The editor has
been launched, and `unreal/CineEngine3/CineEngine3.uproject` was created with engine
association 5.9. Its path is configured in `.env`, and the strict Unreal prerequisite
checks pass. Movie Render Queue, Python Editor Script Plugin, MetaHuman Creator,
and MetaHuman Animator are enabled in the project. An isolated commandlet startup
loaded all four plugins and executed Python successfully. MetaHuman Creator Core
Data is installed. A fresh startup check found its texture model and body textures,
loaded the required Python classes, and exited successfully without the earlier
missing-content warning. CineEngine3 has been launched again after installation.
A first static 48-frame 1080p render and MP4 export passed file checks. Clean
assembly, animation, and CLI feasibility remain pending; the service render
backend remains `mock`. See [first-render results](first-metahuman-render.md).
The service and render adapters remain scaffolds.

Use the environment from the repository root:

```bash
cd /Users/neuronz/LearnReact/Q
source scripts/activate-env.sh
python scripts/check-environment.py
```

The activation script selects Q's virtual environment, loads the local `.env`,
selects the configured FFmpeg build, and uses `/Applications/Xcode.app` if present.
It is intended to be sourced in the project terminal rather than changing global
shell or developer-tool settings.

Installed and verified:

- Native arm64 Python 3.12.16 virtual environment, with Q installed editable.
- FastAPI, Pydantic v2, Uvicorn, pytest, and JSON Schema dependencies.
- Git, Git LFS, Node, FFmpeg/FFprobe, and the libass subtitle filter.
- Epic Games Launcher and Unreal Engine 5.9.0 (build 61469031) installed; required
  plugin startup verified with the renderer disabled. Creator Core Data installed
  and checked: one texture synthesis model and seven body texture assets.
- Local configuration with mode 0600, runtime root with mode 0700, existing owned
  token file with mode 0600, and all planned runtime subdirectories.
- Package dependency consistency and import checks; no application tests are
  claimed by the placeholder test modules.

Exact Python package versions are saved in
`requirements-macos-arm64-py312.lock`. Tool and configuration observations are
saved in [environment-status.json](environment-status.json). This is a snapshot;
rerun the checker after installation or configuration changes.

To recreate the Python environment on a matching Mac:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-macos-arm64-py312.lock
python -m pip install --no-deps -e .
```

Keep an existing `.env` and bearer token when recreating the virtual environment.
For a first installation, copy `.env.example` to `.env`, set its permissions to
0600, choose the full FFmpeg paths, and provision the runtime root/token with the
bootstrap script after dependencies are present. Development defaults to `mock`.
Mock selection configures the intended mode; the adapter itself is pending.

Remaining rendering setup:

1. Let the reopened `unreal/CineEngine3/CineEngine3.uproject` finish loading.
   Confirm that the missing Core Data warning is gone before creating a character.
2. Create one MetaHuman and a short Level Sequence, then run a manual Movie Render
   Queue render. Record results in [compatibility.md](compatibility.md); plugin
   startup alone does not establish MetaHuman or rendering compatibility.
3. Source the activation script and rerun the toolchain presence checks:

   ```bash
   python scripts/check-environment.py --require-unreal
   ```

   This checks toolchain presence and configured paths. Render/MetaHuman
   compatibility still requires the human-operated gates in
   [compatibility.md](compatibility.md).

For future component changes, this Mac uses **Epic Games Launcher Preview
0.137.0**. Save and close Unreal Editor first, then select **Develop → Tools →
UE 5.9 → … → Manage modules and plugins**. Enable components such as **MetaHuman
Creator Core Data** in the modules list and apply. Keep the editor closed until
installation finishes. Epic's current [download guide](https://www.unrealengine.com/download)
uses Develop → Tools; **Unreal Engine → Library → Options** applies to the Legacy
launcher. The Preview registry confirms the engine at
`/Users/Shared/Epic Games/UE_5.9`, with `metahuman_content` among installed tags.

The project plugin configuration uses these verified internal names:

| Editor label | Project plugin name |
| --- | --- |
| Movie Render Queue | `MovieRenderPipeline` |
| Python Editor Script Plugin | `PythonScriptPlugin` |
| MetaHuman Creator | `MetaHumanCharacter` |
| MetaHuman Animator | `MetaHuman` |

Both startup checks used temporary projects with the same plugin list and
`-run=pythonscript -nullrhi`. The initial check found missing Creator Core Data.
After installation, the second check exited with code 0, mounted all four plugins,
found the Core Data model and textures, and logged `Q_METAHUMAN_CORE_DATA_OK`.
`MoviePipelineQueueSubsystem`, `MetaHumanCharacter`, and `MetaHumanPerformance`
were available through Unreal Python. The earlier missing-content warning was
absent. See [plugin-setup-status.json](plugin-setup-status.json) for the backup,
initial probe, and latest verification log paths. These commandlet checks did not
initialize Metal rendering, create a character, or render frames.

Xcode 27.3 is the installed candidate for this macOS 27.0.1 host. The earlier
Xcode 26.1.1 recommendation was corrected during setup. Keep the observed local
results separate from vendor compatibility claims; consult the
[Apple host requirements](https://developer.apple.com/xcode/system-requirements),
[Epic Mac requirements](https://dev.epicgames.com/documentation/en-us/unreal-engine/macos-development-requirements-for-unreal-engine),
and [MetaHuman setup guide](https://dev.epicgames.com/documentation/metahuman/getting-started-with-metahuman-creator-in-unreal-engine?lang=en-US)
when changing versions.

If Xcode reports a missing Metal compiler, install its separate component:

```bash
xcodebuild -downloadComponent MetalToolchain
xcrun --kill-cache
xcrun --sdk macosx metal --version
```

The environment checker tests the SDK and Metal compiler separately from the
presence of Xcode. A partially downloaded Unreal folder is not a configured editor.
Refreshing the `xcrun` cache resolved the placeholder compiler lookup after the
Metal component installation on this workstation.

No launch agent is registered until a worker entry point exists and its shutdown
and recovery behavior has been verified. Keychain access remains a separate gate;
the current development environment uses the protected token-file fallback.
