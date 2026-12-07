# QuackAttack

> 🇬🇧 [Read in English](README.md)

**Port nativo para Windows**, no oficial y experimental, de *Disney's Donald Duck: Quack Attack* (PlayStation, versión europea, serie `SLES-03099`), hecho con el framework de recompilación estática [psxrecomp](https://github.com/mstan/psxrecomp).

> **Este repositorio no contiene datos del juego.** Necesitas tu propia copia obtenida legalmente. Nada del disco (ejecutable, recursos, tarjetas de memoria, BIOS) está ni estará incluido aquí.

## Estado

Experimental (`"status": "exploring"` en `.recomp.json`). En el equipo del autor, con la versión en español («Disney Pato Donald - Cuac Attack») [TODO: confirmar antes de publicar]:

- Compila y arranca hasta la pantalla de título.
- El primer nivel se pudo jugar de principio a fin, con algunos tirones. El sonido funciona.
- Casi todo el resto del juego no se ha probado. Es probable que haya errores.

## Qué necesitas

- Windows 10/11 (64 bits). [TODO: confirmar]
- Tu propia copia del juego como volcado `.cue` + `.bin` (versión europea, `SLES-03099`). Las huellas de `game.toml` (MD5, SHA-1, CRC32 y tamaño) sirven para comprobar que tu volcado es el correcto.
- [Git](https://git-scm.com/).
- El paquete de compilador `cmake-clang-v1`, versión 1.0.14 o superior, que acompaña a psxrecomp (incluye CMake, Ninja y Clang/LLVM). [TODO: confirmar si el framework lo descarga solo o hay que instalarlo a mano]
- Python 3. [TODO: confirmar si hace falta aparte del paquete de compilador]

## Compilar y ejecutar

> **Pendiente de verificar:** los pasos de abajo están reconstruidos a partir del flujo de trabajo del autor. Se comprobarán con un clon limpio antes de dar esta sección por definitiva.

```bat
git clone --recurse-submodules <url-de-este-repositorio>
cd QuackAttack

:: 0. (Puede hacer falta) evitar un error de compilación en la biblioteca fmt incluida
git -C psxrecomp apply --ignore-whitespace ..\scripts\fix-fmt-consteval.patch

:: 1. Generar el código del juego a partir de TU disco (se queda en tu equipo)
python psxrecomp\psxrecomp_cli.py generate --disc ruta\a\tu\juego.cue

:: 2. Compilar
python psxrecomp\psxrecomp_cli.py rebuild --build-dir build-release --no-pgo

:: 3. Ejecutar
.\build-release\QuackAttack.exe --game game.toml --disc ruta\a\tu\juego.cue
```

[TODO: confirmar los parámetros exactos de `generate` y `rebuild` en la prueba de clon limpio.]

## Problemas conocidos

- Con Clang 22.1.8 la compilación puede fallar en la biblioteca `fmt` incluida (`FMT_CONSTEVAL`). El autor lo resolvió con un parche de una línea, `scripts/fix-fmt-consteval.patch` (paso 0 de arriba). [TODO: confirmar en la prueba de clon limpio si el parche hace falta y si se aplica bien; avisar al autor del framework si es así.]
- Los tiempos de carga y otros comportamientos pueden diferir de la consola original.

## Qué contiene este repositorio

Solo configuración y herramientas: `game.toml`, `seeds/`, `symbols.toml`, `codegen_setup.c`, scripts de compilación y similares.

**No** contiene, y nunca debes subir:

- imágenes de disco (`.bin`, `.cue`, `.iso`) ni archivos extraídos de ellas;
- `generated/` (código del juego producido a partir de tu disco);
- `build-release/`, binarios compilados ni paquetes `.zip`;
- archivos de tarjeta de memoria (`.mcd`) ni de BIOS.

## Aviso legal

Es un proyecto de aficionados, no oficial, sin relación con Disney, Ubisoft ni Sony y sin su respaldo. Todas las marcas y el contenido del juego pertenecen a sus respectivos propietarios. Esto no es asesoría legal: eres responsable de usar solo software que poseas y de cumplir las leyes de tu país.

## Créditos

- [psxrecomp](https://github.com/mstan/psxrecomp), de mstan, el framework de recompilación en el que se basa este port (licencia PolyForm Noncommercial 1.0.0).
- [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), de RetroPortingToolKit (licencia MIT, Copyright (c) 2026 Matthew Stanley).
- Otros componentes incluidos en el paquete de compilador conservan sus propias licencias.

## Licencia

Copyright 2026 WasR. Los archivos de este repositorio se publican bajo la [PolyForm Noncommercial License 1.0.0](LICENSE): puedes usarlos, modificarlos y compartirlos solo con fines no comerciales. Esta licencia cubre únicamente este repositorio, no el juego ni su contenido.

psxrecomp y recomp-ui son proyectos independientes con sus propias licencias; consulta sus repositorios.
