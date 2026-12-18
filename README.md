# Q

Independent CineEngine 3 project.

Repository scaffold based on the v0.3.1-r3 plan. Runtime implementation and target
Mac feasibility checks are pending. Contract schemas reject all inputs until their
definitions are implemented; test modules contain placeholders and no test cases.

```text
Q/
├── README.md
├── CINEENGINE3_IMPLEMENTATION.md
├── .env.example
├── pyproject.toml
├── service/
│   ├── api/
│   ├── catalog/
│   ├── compiler/validators.py
│   ├── jobs/
│   ├── worker/
│   ├── adapters/
│   ├── audio/
│   ├── postprocess/
│   └── persistence/
├── plugins/visualization/earth_sun/
├── contracts/
│   ├── scene.schema.json
│   ├── character.schema.json
│   ├── environment.schema.json
│   ├── style.schema.json
│   ├── voice.schema.json
│   ├── audio-plan.schema.json
│   ├── render-package.schema.json
│   ├── visualization-plugin.schema.json
│   └── render-manifest.schema.json
├── unreal/Config/Presets/
├── scripts/
│   ├── bootstrap-macos.sh
│   └── com.cineengine3.worker.plist.template
├── tests/
│   ├── unit/test_validators.py
│   └── contract/
│       ├── test_contracts.py
│       └── fixtures/valid_contracts.json
└── Docs/
    ├── README.md
    ├── compatibility.md
    ├── implementation-plan-r3.pdf
    ├── reviews/
    ├── specification/
    ├── references/
    └── setup/
```

The plan's documentation directory uses `Docs/` here to match this repository's
existing documentation structure. Python packages include `__init__.py`; empty
plugin and Unreal preset directories include `.gitkeep` so Git preserves them.

See the [implementation plan](CINEENGINE3_IMPLEMENTATION.md),
[review](Docs/reviews/v0.3.1-r3-review.md), and
[compatibility gates](Docs/compatibility.md) for the next implementation work.
The [documentation index](Docs/README.md) retains the original reference bundle.
Python runtime and development dependencies are defined in `pyproject.toml`, with
resolved versions in `requirements-macos-arm64-py312.lock`. Application entry points
remain to be implemented.

Use the installed development environment from the repository root:

```bash
source scripts/activate-env.sh
python scripts/check-environment.py
```

See [macOS setup and current status](Docs/setup-macos.md) for recreation steps and
the remaining Xcode/Unreal installation work.

## Unreal project checkout

The Unreal project descriptor is at `unreal/CineEngine3/CineEngine3.uproject` and
targets Unreal Engine 5.9.0. This repository push contains the descriptor and
configuration/code only; private MetaHuman `Content/` assets remain local and are
not pushed. On a new machine, install the matching Unreal Engine version, clone
the repository, supply the project Content separately, then open the `.uproject`.
Generated `Saved/`, `Intermediate/`, and `DerivedDataCache/` directories are
intentionally excluded.
