# QuackAttack

> 🇪🇸 [Leer en español](README.es.md)

Unofficial, experimental **native Windows port** of *Disney's Donald Duck: Quack Attack* (PlayStation, serial `SLES-03099`), built with the [psxrecomp](https://github.com/mstan/psxrecomp) static recompilation framework. It has been tested with the Spanish release, "Disney Pato Donald - Cuac Attack".

> **This repository contains no game data.** You need your own legally obtained copy of the game. Nothing from the disc (executable, assets, memory cards, BIOS) is, or will ever be, included here.

## Screenshots

![Title screen (Spanish release)](docs/screenshots/Title.png)

![The launcher with the disc verified](docs/screenshots/Launcher.png)

## Status

Experimental (`"status": "exploring"` in `.recomp.json`). Latest test: a clean clone of this repository, built by following the steps below on Windows 11, with the Spanish release:

- It builds and boots to the title screen.
- The first level was played from start to finish; audio works, with a few minor stutters. Loading times can be uneven.
- Most of the rest of the game has not been tested. Expect bugs.
- Only the Spanish release has been tested. The fingerprints in `game.toml` match a single dump; other editions are unverified.

## What you need

- Windows 11, 64-bit (tested). Windows 10 has not been tested.
- Your own copy of the game as a `.cue` + `.bin` dump (`SLES-03099`). The fingerprints in `game.toml` (MD5, SHA-1, CRC32, size) let you check that your dump is the right one.
- No PlayStation BIOS is needed: psxrecomp bundles OpenBIOS, an open-source BIOS.
- [Git for Windows](https://git-scm.com/).
- [Python 3](https://www.python.org/) (tested with 3.12). It runs the psxrecomp command-line tool.
- The `cmake-clang-v1` toolchain package (CMake, Ninja and Clang/LLVM). The psxrecomp tool is meant to download it for you on first use. (Not yet verified on a machine without the toolchain: the test above was done on one that already had it.)
- Several GB of free disk space (roughly 3 GB, estimated: about 150 MB of generated code plus the build folder).

## Build and run

Run these commands in `cmd`. Steps 1 and 2 take a while and print little while they work.

```bat
git clone --recurse-submodules https://github.com/Wasongas/QuackAttack
cd QuackAttack

:: 0. Required: work around a build error in the bundled fmt library
git -C psxrecomp apply --ignore-whitespace ..\scripts\fix-fmt-consteval.patch

:: 1. Generate the game code from YOUR disc (it stays on your machine)
python psxrecomp\psxrecomp_cli.py generate --config game.toml --project-root . --disc path\to\your\game.cue

:: 2. Build
python psxrecomp\psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --no-pgo

:: 3. Run
build-release\QuackAttack.exe --game game.toml --disc path\to\your\game.cue
```

Notes:

- No separate step to build the recompiler tools is needed: `generate` does it.
- This repository pins the exact framework versions it was tested with (psxrecomp `v0.3.2-alpha-3062-ga343b085`, recomp-ui `coverage-20261018-441-g7b519c0`).
- `--no-pgo` skips an optional optimisation step.

## How it works

The original game's main executable (`SLES_030.99`) is a small loader that reads the real game from the disc and decompresses it when the game starts. psxrecomp translates the loader to native code ahead of time and, while you play, captures and compiles the game code that gets loaded. Until a piece of code has been compiled it runs in a slower compatibility mode, so a new area can run worse the first time you reach it.

While you play, a file called `overlay_captures.json` may appear next to the game. It contains snapshots of the game's code taken from your disc, so keep it on your machine and never publish it.

## Known issues

- **The `fmt` build error.** In a clean clone the build fails inside the bundled `fmt` library (`FMT_CONSTEVAL`, "call to consteval function ... is not a constant expression") unless you apply `scripts/fix-fmt-consteval.patch` first (step 0). The author's build used Clang 22.1.8.
- Loading times and other behaviour may differ from the original console.
- Only the first level has been tested.

## What this repository contains

Only configuration and tooling: `game.toml`, `seeds/`, `symbols.toml`, `codegen_setup.c`, build scripts and the like.

It does **not** contain, and you should never commit:

- disc images (`.bin`, `.cue`, `.iso`) or files extracted from them (`disc/`);
- `generated/` (game code produced from your disc);
- `build-release/`, compiled binaries or `.zip` packages;
- `saves/` and memory card files (`.mcd`), or BIOS files;
- `overlay_captures.json`.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Disney, Ubisoft or Sony. All trademarks and game content belong to their respective owners. This is not legal advice; you are responsible for using only software you own and for following the laws of your country.

## Credits

- [psxrecomp](https://github.com/mstan/psxrecomp) by mstan, the recompilation framework this port is built on (PolyForm Noncommercial License 1.0.0).
- [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) by RetroPortingToolKit (MIT License, Copyright (c) 2026 Matthew Stanley).
- Other components bundled in the toolchain package keep their own licenses.

## License

Copyright 2026 WasR. The files in this repository are licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE): you may use, modify and share them for noncommercial purposes only. This license covers only this repository, not the game or its content.

psxrecomp and recomp-ui are separate projects with their own licenses; see their repositories.
