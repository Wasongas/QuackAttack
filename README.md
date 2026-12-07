# QuackAttack

> 🇪🇸 [Leer en español](README.es.md)

Unofficial, experimental **native Windows port** of *Disney's Donald Duck: Quack Attack* (PlayStation, European release, serial `SLES-03099`), built with the [psxrecomp](https://github.com/mstan/psxrecomp) static recompilation framework.

> **This repository contains no game data.** You need your own legally obtained copy of the game. Nothing from the disc (executable, assets, memory cards, BIOS) is, or will ever be, included here.

## Status

Experimental (`"status": "exploring"` in `.recomp.json`). On the author's machine, with the Spanish release ("Disney Pato Donald - Cuac Attack") [TODO: confirm before publishing]:

- It builds and boots to the title screen.
- The first level was playable from start to finish, with some stuttering. Sound works.
- Most of the game has not been tested. Expect bugs.

## What you need

- Windows 10/11 (64-bit). [TODO: confirm]
- Your own copy of the game as a `.cue` + `.bin` dump (European release, `SLES-03099`). The fingerprints in `game.toml` (MD5, SHA-1, CRC32, size) let you check that your dump is the right one.
- [Git](https://git-scm.com/).
- The `cmake-clang-v1` toolchain package, version 1.0.14 or newer, which comes with psxrecomp (it bundles CMake, Ninja and Clang/LLVM). [TODO: confirm whether the framework downloads it automatically or it must be installed by hand]
- Python 3. [TODO: confirm whether it is needed separately from the toolchain]

## Build and run

> **Pending verification:** the steps below are reconstructed from the author's own workflow. They will be checked with a clean clone before this section is considered final.

```bat
git clone --recurse-submodules <this-repository-url>
cd QuackAttack

:: 0. (May be needed) work around a build error in the bundled fmt library
git -C psxrecomp apply --ignore-whitespace ..\scripts\fix-fmt-consteval.patch

:: 1. Generate the game code from YOUR disc (stays on your machine)
python psxrecomp\psxrecomp_cli.py generate --disc path\to\your\game.cue

:: 2. Build
python psxrecomp\psxrecomp_cli.py rebuild --build-dir build-release --no-pgo

:: 3. Run
.\build-release\QuackAttack.exe --game game.toml --disc path\to\your\game.cue
```

[TODO: confirm the exact flags of `generate` and `rebuild` in the clean-clone test.]

## Known issues

- With Clang 22.1.8 the build may fail inside the bundled `fmt` library (`FMT_CONSTEVAL`). The author worked around it with a one-line patch, `scripts/fix-fmt-consteval.patch` (step 0 above). [TODO: confirm in the clean-clone test whether the patch is needed and that it applies cleanly; report it upstream if so.]
- Loading times and other behaviour may differ from the original console.

## What this repository contains

Only configuration and tooling: `game.toml`, `seeds/`, `symbols.toml`, `codegen_setup.c`, build scripts and the like.

It does **not** contain, and you should never commit:

- disc images (`.bin`, `.cue`, `.iso`) or files extracted from them;
- `generated/` (game code produced from your disc);
- `build-release/`, compiled binaries or `.zip` packages;
- memory card files (`.mcd`) or BIOS files.

## Legal

This is an unofficial fan project, not affiliated with or endorsed by Disney, Ubisoft or Sony. All trademarks and game content belong to their respective owners. This is not legal advice; you are responsible for using only software you own and for following the laws of your country.

## Credits

- [psxrecomp](https://github.com/mstan/psxrecomp) by mstan, the recompilation framework this port is built on (PolyForm Noncommercial License 1.0.0).
- [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui) by RetroPortingToolKit (MIT License, Copyright (c) 2026 Matthew Stanley).
- Other components bundled in the toolchain package keep their own licenses.

## License

Copyright 2026 WasR. The files in this repository are licensed under the [PolyForm Noncommercial License 1.0.0](LICENSE): you may use, modify and share them for noncommercial purposes only. This license covers only this repository, not the game or its content.

psxrecomp and recomp-ui are separate projects with their own licenses; see their repositories.
