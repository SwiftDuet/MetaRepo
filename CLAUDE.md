# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A meta-repository for the SwiftDuet project. It holds no code of its own: every directory is a git submodule pointing at a repository of the `SwiftDuet` GitHub organisation (see `.gitmodules`).

| Path | Repository | What it is |
|---|---|---|
| `SwiftDuet/` | SwiftDuet | The framework: desktop apps whose UI is a web page in the system webview, plus the `sdgen`, `sdcassette` and `sdbundler` tools |
| `SampleApps/Clicker/` | Clicker | The basics, plain HTML/JS frontend |
| `SampleApps/DuetPaint/` | DuetPaint | React + TypeScript frontend (Vite) |
| `SampleApps/CassetteApp/` | CassetteApp | Svelte + TypeScript frontend packed in a cassette; `HotReloadable` trait |
| `SampleApps/UUIDBar/` | UUIDBar | Status-item (tray) app; model in a separate dynamic-library package `UUIDModel` |
| `Tools/CreateAppAssistant/` | CreateAppAssistant | Wizard that creates SwiftDuet projects; React + TypeScript frontend with Fósforo VFD, in a cassette in the resource bundle |
| `Artwork/` | Artwork | Project logos (all rights reserved, not MIT) |

SwiftDuet's version, which `sdgen`, `sdcassette` and `sdbundler` share and print with `--version`, is set with `SwiftDuet/Scripts/SetVersion.sh X.Y.Z` (without an argument, it prints the current one), and released by tagging that commit with the version (`0.0.1`, no `v`).

`SwiftDuet/CLAUDE.md` holds the framework's own commands, architecture and conventions; follow it for any work inside `SwiftDuet/`. Its `Documentation/SampleApps.md` describes the sample apps; `Tools/CreateAppAssistant/Documentation/ModelProjectOrganization.md`, the layout they all follow, and that the projects CreateAppAssistant makes follow. Keep it in step with the sample apps.

## Working across submodules

- Never create a branch or a worktree in this meta-repo, not even to work on a branch of a submodule: its commits only record which submodule commits go together, so they go straight on `main`. The hook `.claude/hooks/block-meta-repo-branches.py` refuses `git branch <name>`, `git checkout -b`, `git switch -c`, `git worktree add` and `EnterWorktree` here; it doesn't apply inside the submodules.
- Each submodule is its own git repository. Commit inside the submodule first, then commit the updated submodule pointer in this meta-repo, on `main`. Commit and push only when asked.
- `git submodule update --init --recursive` after cloning; `git submodule status` shows the pinned commits.
- The sample apps depend on SwiftDuet by URL (`https://github.com/SwiftDuet/SwiftDuet.git`, branch `main`), not on `SwiftDuet/` here, so local framework changes don't reach them until pushed. To try unpushed changes, from the sample app's directory:

```bash
swift package edit SwiftDuet --path ../../SwiftDuet
```

```bash
swift package unedit SwiftDuet
```

## Sample app commands

Each sample is a SwiftPM package (Swift 6.4, macOS 14) with `Package.swift`, `Distribute.yaml` (sdbundler profiles `Mac`, `Windows`, `Linux`), `Sources/`, `Tests/` and `Scripts/` (Python 3; documented in each `Scripts/README.md`). The scripts expect `sdgen`, `sdcassette` and `sdbundler` on the `PATH`, and Node.js/npm for the Vite frontends.

- `Scripts/Run.py`: build the frontend if any, pack the cassette if any, run the debug build.
- `Scripts/Distribute.py [profile]`: same, then `sdbundler` into `Distributables/`.
- `Scripts/Gen.py`: generate the JS/TS bindings once from the windows' Swift declarations.
- `Scripts/HotGen.py`: regenerate them whenever those declarations change (sdgen's watch mode).
- `Scripts/BuildFrontend.py`, `Scripts/HotRunFrontend.py`, `Scripts/HotRun.py`: Vite frontends only (DuetPaint, CassetteApp).
- `swift test` and `swift test --filter <TestName>` in the sample's directory.

CassetteApp doesn't build until `Run.py` or `Distribute.py` has generated `Sources/Frontend` and `Sources/FrontendCassette` (not committed). Clicker commits the JavaScript that `sdgen` generates.
