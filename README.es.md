# QuackAttack

> 🇬🇧 [Read in English](README.md)

**Port nativo para Windows**, no oficial y experimental, de *Disney's Donald Duck: Quack Attack* (PlayStation, serie `SLES-03099`), hecho con el framework de recompilación estática [psxrecomp](https://github.com/mstan/psxrecomp). Se ha probado con la versión en español, «Disney Pato Donald - Cuac Attack».

> **Este repositorio no contiene datos del juego.** Necesitas tu propia copia obtenida legalmente. Nada del disco (ejecutable, recursos, tarjetas de memoria, BIOS) está ni estará incluido aquí.

## Kit de instalación (pre-release)

Si solo quieres probar el port, hay un kit de instalación para Windows en [Releases](https://github.com/Wasongas/QuackAttack/releases/tag/v0.1.0-kit). **No contiene datos del juego ni BIOS de Sony**: lo abres, le indicas tu propio `.cue` + `.bin` y genera y compila el juego en tu PC. La primera vez necesita internet y tardó unos 7 minutos en nuestro PC de prueba. En un PC de prueba sin Python ni CMake instalados funcionó sin instalarlos.

Es un pre-release: probado solo en dos PCs y con el ejecutable sin firmar. El rendimiento depende del PC: en nuestras pruebas controladas (quieto al inicio del nivel 1) fue de unos 45-53 fps en un sobremesa con Ryzen 5 5600G y de unos 31-36 fps en un portátil con i5-9300H (el original va a 50). Consulta las notas del release para más detalles.

Para compilar desde el código fuente, sigue los pasos de abajo.

## Capturas de pantalla

<sub>Las capturas se muestran a modo ilustrativo; el contenido del juego pertenece a sus propietarios.</sub>

![Pantalla de título (edición española)](docs/screenshots/Title.png)

![El lanzador con el disco verificado](docs/screenshots/Launcher.png)

## Estado

Experimental (`"status": "exploring"` en `.recomp.json`). Última prueba: un clon limpio de este repositorio, compilado siguiendo los pasos de abajo en Windows 11, con la versión en español:

- Compila y arranca hasta la pantalla de título.
- El primer nivel se jugó de principio a fin; el sonido funciona, con algunos tirones leves. Los tiempos de carga pueden ser irregulares.
- Casi todo el resto del juego no se ha probado. Es probable que haya errores.
- Solo se ha probado la versión en español. Las huellas de `game.toml` corresponden a un único volcado; las demás ediciones no están verificadas.

## Qué necesitas

- Windows 11 de 64 bits (probado). Windows 10 no se ha probado.
- Tu propia copia del juego como volcado `.cue` + `.bin` (`SLES-03099`). Las huellas de `game.toml` (MD5, SHA-1, CRC32 y tamaño) sirven para comprobar que tu volcado es el correcto.
- No hace falta ningún BIOS de PlayStation: psxrecomp incluye OpenBIOS, un BIOS de código abierto.
- [Git for Windows](https://git-scm.com/).
- [Python 3](https://www.python.org/) (probado con 3.12). Ejecuta la herramienta de línea de comandos de psxrecomp.
- El paquete de compilador `cmake-clang-v1` (CMake, Ninja y Clang/LLVM). La herramienta de psxrecomp está pensada para descargarlo sola la primera vez. (El kit de instalación lo descargó automáticamente en un PC de prueba que no lo tenía; esta vía por línea de comandos no se ha verificado en una máquina así.)
- Varios GB de espacio libre en disco (unos 3 GB, estimado: unos 150 MB de código generado más la carpeta de compilación).

## Compilar y ejecutar

Ejecuta estos comandos en `cmd`. Los pasos 1 y 2 tardan un buen rato y muestran poco mientras trabajan.

```bat
git clone --recurse-submodules https://github.com/Wasongas/QuackAttack
cd QuackAttack

:: 0. Necesario: evitar un error de compilación en la biblioteca fmt incluida
git -C psxrecomp apply --ignore-whitespace ..\scripts\fix-fmt-consteval.patch

:: 1. Generar el código del juego a partir de TU disco (se queda en tu equipo)
python psxrecomp\psxrecomp_cli.py generate --config game.toml --project-root . --disc ruta\a\tu\juego.cue

:: 2. Compilar
python psxrecomp\psxrecomp_cli.py rebuild --config game.toml --project-root . --build-dir build-release --no-pgo

:: 3. Ejecutar
build-release\QuackAttack.exe --game game.toml --disc ruta\a\tu\juego.cue
```

Notas:

- No hace falta un paso aparte para construir las herramientas del recompilador: `generate` lo hace.
- Este repositorio fija las versiones exactas del framework con las que se probó (psxrecomp `v0.3.2-alpha-3062-ga343b085`, recomp-ui `coverage-20261018-441-g7b519c0`).
- `--no-pgo` omite un paso opcional de optimización.

## Cómo funciona

El ejecutable principal del juego original (`SLES_030.99`) es un cargador pequeño que lee el juego real del disco y lo descomprime al arrancar. psxrecomp traduce el cargador a código nativo de antemano y, mientras juegas, captura y compila el código del juego que se va cargando. Hasta que un trozo de código está compilado, se ejecuta en un modo de compatibilidad más lento, así que una zona nueva puede ir peor la primera vez que llegas a ella. En nuestras pruebas con el kit de instalación, apagar esta compilación en segundo plano no supuso una diferencia apreciable en los fps; consulta las notas del release.

Mientras juegas puede aparecer junto al juego un archivo llamado `overlay_captures.json`. Contiene copias del código del juego tomadas de tu disco, así que guárdalo en tu equipo y no lo publiques nunca.

Para ver lo que se averiguó sobre el juego (estructura del disco, formato de archivos, funcionamiento), consulta [docs/TECHNICAL_NOTES.es.md](docs/TECHNICAL_NOTES.es.md).

## Notas técnicas

Lo que aprendí sobre los archivos de datos del juego al ponerlo en marcha. Se agradecen correcciones y aportes.

### Recompilación estática, no descompilación

El resultado es código nativo traducido automáticamente, no código fuente legible. Los nombres de `symbols.toml` son etiquetas que puse yo al explorar, no los originales.

### Formato contenedor: `COMBIN.DAT` y `STUB.ICD`

Ambos archivos son una sucesión de *streams*. Cada stream es una serie de bloques y termina con cuatro bytes a cero:

```
[tamaño descomprimido: u32 LE][tamaño comprimido: u32 LE][datos]
```

Si el tamaño comprimido es menor que el descomprimido, los datos están comprimidos con LZO1X; si no, están guardados tal cual. (Sacado de la rutina de descompresión del cargador, `FUN_801eff8c`, con el decodificador LZO1X en `FUN_801ebafc`.)

`COMBIN.DAT` contiene siete streams, en el orden en que los lee el cargador: `tim`, `vb`, `xtp`, `sys`, `pxe head`, `pxe file`, `img`.

### Recuperar el ejecutable del juego

`pxe head` es una cabecera PS-X EXE de 2048 bytes y `pxe file` es el código que la sigue (unos 532 KB). Juntos forman un ejecutable estándar de PS1 que se puede cargar en Ghidra con `ghidra_psx_ldr`. `STUB.ICD` tiene dos streams (cabecera y cuerpo) con el mismo formato.

`tools/descomprimir.py` hace todo esto:

```bat
python tools/descomprimir.py COMBIN.DAT
```

Guarda cada stream en una carpeta `COMBIN_out/` y arma `COMBIN_juego.exe`. El script no contiene datos del juego; lo que produce sale de tu propio disco y nunca debe subirse al repositorio.

Un posible siguiente paso es pasar el ejecutable recuperado al recompilador por adelantado, en lugar de capturar el código durante la ejecución.

## Problemas conocidos

- **El error de `fmt` al compilar.** En un clon limpio la compilación falla dentro de la biblioteca `fmt` incluida (`FMT_CONSTEVAL`, «call to consteval function ... is not a constant expression») si antes no aplicas `scripts/fix-fmt-consteval.patch` (paso 0). La compilación del autor usó Clang 22.1.8.
- Los tiempos de carga y otros comportamientos pueden diferir de la consola original.
- Solo se ha probado el primer nivel.
- El error de `fmt` se ha reportado al proyecto original: [psxrecomp#1110](https://github.com/RetroPortingToolKit/psxrecomp/issues/1110).

## Qué contiene este repositorio

Solo configuración y herramientas: `game.toml`, `seeds/`, `symbols.toml`, `codegen_setup.c`, scripts de compilación y similares.

**No** contiene, y nunca debes subir:

- imágenes de disco (`.bin`, `.cue`, `.iso`) ni archivos extraídos de ellas (`disc/`);
- `generated/` (código del juego producido a partir de tu disco);
- `build-release/`, binarios compilados ni paquetes `.zip`;
- `saves/` ni archivos de tarjeta de memoria (`.mcd`), ni archivos de BIOS;
- `overlay_captures.json`;
- las carpetas `*_out/` y los `.exe` que produce `tools/descomprimir.py` (salen de tu disco).

El kit de instalación para Windows se distribuye como archivo adjunto de un [release](https://github.com/Wasongas/QuackAttack/releases/tag/v0.1.0-kit), no se sube a este repositorio. No contiene datos del juego. Incluye una imagen de portada de otro juego (Sonic 1) que viene con los recursos de la interfaz del framework; se eliminará en una versión futura.

## Aviso legal

Es un proyecto de aficionados, no oficial, sin relación con Disney, Ubisoft ni Sony y sin su respaldo. Todas las marcas y el contenido del juego pertenecen a sus respectivos propietarios. Esto no es asesoría legal: eres responsable de usar solo software que poseas y de cumplir las leyes de tu país.

## Créditos

- [psxrecomp](https://github.com/mstan/psxrecomp), de mstan, el framework de recompilación en el que se basa este port (licencia PolyForm Noncommercial 1.0.0).
- [recomp-ui](https://github.com/RetroPortingToolKit/recomp-ui), de RetroPortingToolKit (licencia MIT, Copyright (c) 2026 Matthew Stanley).
- Otros componentes incluidos en el paquete de compilador conservan sus propias licencias.

## Licencia

Copyright 2026 WasR. Los archivos de este repositorio se publican bajo la [PolyForm Noncommercial License 1.0.0](LICENSE): puedes usarlos, modificarlos y compartirlos solo con fines no comerciales. Esta licencia cubre únicamente este repositorio, no el juego ni su contenido.

psxrecomp y recomp-ui son proyectos independientes con sus propias licencias; consulta sus repositorios.
