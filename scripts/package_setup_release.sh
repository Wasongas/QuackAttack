#!/usr/bin/env bash
# Builds the QuackAttack setup kit: no game data, no generated game C.
# Usage (from the repo root, run by CI):
#   scripts/package_setup_release.sh <build-dir> <artifact> <recompiler-build>
set -euo pipefail
BUILD_DIR="${1:?build dir}"
ARTIFACT="${2:?artifact, e.g. windows-x64}"
RECOMPILER_BUILD="${3:?recompiler build dir}"

exec bash psxrecomp/tools/package_setup_host.sh \
  --build-dir "${BUILD_DIR}" \
  --artifact "${ARTIFACT}" \
  --zip-prefix quackattack \
  --exe-name QuackAttack \
  --display-name "QuackAttack" \
  --recompiler-build "${RECOMPILER_BUILD}" \
  --exclude-dev-mods \
  --disc-hint "your legally owned SLES-03099 disc image (.cue + .bin)" \
  --project-file CMakeLists.txt --project-file game.toml \
  --project-file game_options.toml --project-file VERSION \
  --project-file codegen_setup.c --project-file codegen_setup.h \
  --project-file psx_symbols.h --project-file symbols.toml \
  --project-file LICENSE \
  --project-dir seeds --project-dir assets