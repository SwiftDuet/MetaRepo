# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A meta-repository for the SwiftDuet project. It holds no code of its own: every directory is a git submodule pointing at a repository of the `SwiftDuet` GitHub organisation (see `.gitmodules`).

| Path | Repository | What it is |
|---|---|---|
| `SwiftDuet/` | SwiftDuet | The framework: desktop apps whose UI is a web page in the system webview, plus its tool, `sd-cli` (subcommands `generate`, `cassette`, `bundle`) |
| `SampleApps/Clicker/` | Clicker | The basics, plain HTML/JS frontend |
| `SampleApps/DuetPaint/` | DuetPaint | React + TypeScript frontend (Vite) |
| `SampleApps/CassetteApp/` | CassetteApp | Svelte + TypeScript frontend packed in a cassette; `HotReloadable` trait |
| `SampleApps/UUIDBar/` | UUIDBar | Status-item (tray) app; model in a separate dynamic-library package `UUIDModel` |
| `SampleApps/SampleOAuthLogin/` | SampleOAuthLogin | Login with Google (OAuth 2.0 + PKCE in the browser, loopback redirect) in three windows; Preact + TypeScript frontend in a cassette; uses `Desktop.openExternally` and the `LoopbackRedirect` product |
| `Tools/CreateAppAssistant/` | CreateAppAssistant | Wizard that creates SwiftDuet projects; React + TypeScript frontend with Fósforo VFD, in a cassette in the resource bundle |
| `Benchmarks/TriBenchmark/` | TriBenchmark | The same app in SwiftDuet, Tauri and Electron, to compare startup, a JSON back-and-forth and size; depends on a SwiftDuet release. `Scripts/Build.py`, `Scripts/Benchmark.py`; `Documentation/Specification.md` is what the three must do |
| `Learn/` | SwiftDuet.github.io | SwiftDuet's website, in Astro, published on GitHub Pages at the root of <https://swiftduet.github.io>, which needs the repository to have that name: the home page, and the lessons for learning SwiftDuet, under `/Learn/`. `LearningPlan.md` lists the lessons; the code of the site comes from the packages in `Examples/`, which depend on a SwiftDuet release |
| `Artwork/` | Artwork | Project logos (all rights reserved, not MIT) |

SwiftDuet's version, which `sd-cli` prints with `--version`, is set with `SwiftDuet/Scripts/SetVersion.sh X.Y.Z` (without an argument, it prints the current one; for a release it also changes the documentation and `Learn/`, whose submodule then has a commit of its own), and released by tagging that commit with the version (`0.0.1`, no `v`).

`SwiftDuet/CLAUDE.md` holds the framework's own commands, architecture and conventions; follow it for any work inside `SwiftDuet/`. Its `Documentation/SampleApps.md` describes the sample apps; `Tools/CreateAppAssistant/Documentation/ModelProjectOrganization.md`, the layout they all follow, and that the projects CreateAppAssistant makes follow. Keep it in step with the sample apps.

## Working across submodules

- Never create a branch or a worktree in this meta-repo, not even to work on a branch of a submodule: its commits only record which submodule commits go together, so they go straight on `main`. The hook `.claude/hooks/block-meta-repo-branches.py` refuses `git branch <name>`, `git checkout -b`, `git switch -c`, `git worktree add` and `EnterWorktree` here; it doesn't apply inside the submodules.
- Each submodule is its own git repository. Commit inside the submodule first, then commit the updated submodule pointer in this meta-repo, on `main`. Commit and push only when asked.
- Commit messages, here and in every submodule, follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): summary`, with `type` one of `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `style`, `chore` or `revert`, the scope optional, and the summary in English, in the imperative, starting in lower case and without a full stop. A breaking change takes `!` before the colon and a `BREAKING CHANGE:` footer. Earlier commits predate this; don't rewrite them.
- In this meta-repo, a commit that moves submodule pointers takes the submodule's directory name as its scope and the type of the most significant commit it brings in (`feat` over `fix` over the rest), as in `fix(SwiftDuet): load the page again when the web process that shows it ends`; one that moves several takes no scope. Changes to the meta-repo's own files are `docs` or `chore`, without a scope.
- `git submodule update --init --recursive` after cloning; `git submodule status` shows the pinned commits.
- The sample apps depend on SwiftDuet by URL (`https://github.com/SwiftDuet/SwiftDuet.git`, `from: "1.0.0"`, up to the next major version), not on `SwiftDuet/` here, so local framework changes don't reach them until released (tagged); raise the version in each `Package.swift` to take a new release. `sd-cli` is always run with `swift run sd-cli`, from the project's directory, in scripts, workflows and documentation: it's the one of the SwiftDuet version that the project resolves to, while one on the `PATH` could be older or newer. Never write anything that needs it installed. To try unpushed changes, from the sample app's directory:

```bash
swift package edit SwiftDuet --path ../../SwiftDuet
```

```bash
swift package unedit SwiftDuet
```

## Sample app commands

Each sample is a SwiftPM package (Swift 6.4, macOS 14) with `Package.swift`, `Distribute.yaml` (`sd-cli bundle` profiles `Mac`, `Windows`, `Linux`), `Sources/`, `Tests/` and `Scripts/` (Python 3; documented in each `Scripts/README.md`). The scripts run `sd-cli` with `swift run sd-cli`, which builds it the first time, and need Node.js/npm for the Vite frontends.

- `Scripts/Run.py`: build the frontend if any, pack the cassette if any, run the debug build.
- `Scripts/Distribute.py [profile]`: same, then `sd-cli bundle` into `Distributables/`.
- `Scripts/Gen.py`: generate the JS/TS bindings once from the windows' Swift declarations.
- `Scripts/HotGen.py`: regenerate them whenever those declarations change (`sd-cli generate --watch`).
- `Scripts/BuildFrontend.py`, `Scripts/HotRunFrontend.py`, `Scripts/HotRun.py`: Vite frontends only (DuetPaint, CassetteApp).
- `swift test` and `swift test --filter <TestName>` in the sample's directory.

CassetteApp doesn't build until `Run.py` or `Distribute.py` has generated `Sources/Frontend` and `Sources/FrontendCassette` (not committed). Clicker commits the JavaScript that `sd-cli generate` writes.
