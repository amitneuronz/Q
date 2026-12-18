# CineEngine 3 documentation

Design and review materials for CineEngine 3 in the independent `Q` repository. Source documents are preserved as reference copies, with their original filenames.

- [Repository implementation specification](../CINEENGINE3_IMPLEMENTATION.md)
- [Target Mac compatibility gates](compatibility.md)
- [macOS environment setup](setup-macos.md) and [machine-readable status](environment-status.json)
- [First MetaHuman render preparation](first-metahuman-render.md) and [observed status](first-render-status.json)
- [MetaHuman idle-motion test](metahuman-idle-test.md)
- [MetaHuman dialogue test](metahuman-dialogue-test.md)
- [MetaHuman automation result](metahuman-automation-result.json)
- [Final dialogue render](metahuman-dialogue-final-render.json)
- [Repository layout and scaffold status](../README.md)
- [Avatar Live review](avatar-live/REVIEW.md) and [refined v0.2.2 draft](avatar-live/AVATAR_LIVE_RENDERING_PLAN_v0.2.2.md)

- [Review and recommended r4 changes](/Users/neuronz/LearnReact/Q/Docs/reviews/v0.3.1-r3-review.md)
- [Implementation specification](/Users/neuronz/LearnReact/Q/Docs/specification/CINEENGINE3_IMPLEMENTATION_v0.3.1-r3.md)
- [Implementation plan PDF](/Users/neuronz/LearnReact/Q/Docs/references/cineengine3-v0.3.1-implementation-plan-r3.pdf)
- [macOS bootstrap script](/Users/neuronz/LearnReact/Q/Docs/setup/scripts/bootstrap-macos.sh)
- [launchd worker template](/Users/neuronz/LearnReact/Q/Docs/setup/scripts/com.cineengine3.worker.plist.template)
- [Environment example](/Users/neuronz/LearnReact/Q/Docs/setup/cineengine3.env.example)

```text
Docs/
├── README.md
├── compatibility.md
├── implementation-plan-r3.pdf
├── reviews/
│   └── v0.3.1-r3-review.md
├── specification/
│   └── CINEENGINE3_IMPLEMENTATION_v0.3.1-r3.md
├── references/
│   └── cineengine3-v0.3.1-implementation-plan-r3.pdf
└── setup/
    ├── cineengine3.env.example
    └── scripts/
        ├── bootstrap-macos.sh
        └── com.cineengine3.worker.plist.template
```

The review links to these local copies. Working setup copies are at
`../scripts/` and `../.env.example`. The PDF is also available at the plan's
repository location, `implementation-plan-r3.pdf`. Installation and feasibility
checks remain pending.
