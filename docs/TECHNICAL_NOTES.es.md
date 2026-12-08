# Notas técnicas

> 🇬🇧 [Read in English](TECHNICAL_NOTES.md)

Lo que se averiguó sobre la versión en español de *Donald Duck: Quack Attack* (PS1, `SLES-03099`) mientras se construía este port. Son notas de ingeniería inversa: **no contienen datos del juego**, solo observaciones sobre cómo está organizado el disco. Las direcciones son direcciones de la RAM de PS1.

Todo esto se dedujo a mano y puede tener errores. Los nombres de funciones que no salen del propio texto del juego son suposiciones. Se agradecen las correcciones.

Herramientas usadas: Ghidra con el cargador `ghidra_psx_ldr`, HxD, DuckStation (para volcar la RAM) y dumpsxiso.

## 1. Los archivos que importan

| Archivo | Qué es |
|---|---|
| `SLES_030.99` | El ejecutable de arranque. Unos 58 KB. Es un **cargador pequeño**, no el juego. Dirección de carga `0x801E6000`, entrada `0x801EB9D8` (ver `game.toml`). |
| `COMBIN.DAT` | El juego real, empaquetado. |
| `STUB.ICD` | Un segundo ejecutable empaquetado. Una vez descomprimido ocupa unos 58 KB, igual que `SLES_030.99`, así que podría ser una copia empaquetada del cargador. No se ha comprobado byte a byte. |

El cargador está en la parte alta de la RAM (`0x801E....`) para poder descomprimir el juego en la parte baja, hacia `0x80010000`.

## 2. El cargador

El cargador imprime mensajes mientras trabaja, lo que facilita seguirlo. En este orden carga estos archivos y luego arranca el juego con `Exec`:

1. `tim` (imágenes)
2. `vb` (banco de sonidos)
3. `xtp`
4. `sys`
5. `pxe head` (la cabecera PS-X EXE del juego)
6. `pxe file` (el ejecutable del juego)
7. `img`

Las partes 1 a 4 y la 7 parecen omitirse cuando hay un indicador de «stub» activado; entonces solo se carga el ejecutable.

Funciones clave (direcciones del cargador; los nombres son descriptivos y son suposiciones):

- `0x801F0A84`: la rutina de carga descrita arriba.
- `0x801EFF8C`: lee un stream empaquetado (ver sección 3).
- `0x801EBAFC`: el descompresor (LZO1X, ver sección 4).

## 3. Formato de los archivos empaquetados

`COMBIN.DAT` y `STUB.ICD` están formados por **streams** colocados uno tras otro, sin relleno.

Un stream es una serie de **bloques**, seguida de cuatro bytes a cero:

```
[u32 LE  tamaño descomprimido]
[u32 LE  tamaño comprimido]
[datos comprimidos]          <- se repite por cada bloque
...
[u32 LE  0]                  <- fin del stream
```

- Si el tamaño comprimido es **menor** que el descomprimido, los datos están comprimidos con LZO1X.
- Si no, los datos están guardados tal cual.

El primer bloque de `STUB.ICD` es `00 08 00 00 74 00 00 00`: se descomprime a 0x800 bytes (2048, el tamaño de una cabecera PS-X EXE) a partir de 0x74 bytes de datos.

`COMBIN.DAT` contiene **7 streams**. Siguiendo el orden del cargador, lo más probable es que sean:

| Stream | Contenido | Tamaño descomprimido aprox. |
|---|---|---|
| 0 | tim | 161 KB |
| 1 | vb | 429 KB |
| 2 | xtp | 704 KB |
| 3 | sys | 1 KB |
| 4 | pxe head | 2 KB |
| 5 | pxe file | 532 KB |
| 6 | img | 962 KB |

Si unes los streams 4 y 5, sale un PS-X EXE válido: el ejecutable del juego. `ghidra_psx_ldr` lo importa directamente.

## 4. LZO1X

El descompresor del cargador sigue el formato estándar LZO1X (un primer byte mayor que 17 empieza con una tirada de literales, copias de los tipos habituales M1 a M4 y, como marca de fin, una copia M4 con distancia 0). No se notó ninguna variación fuera de lo normal.

`tools/descomprimir.py` es una implementación en Python puro. Solo necesita Python 3:

```
python tools\descomprimir.py STUB.ICD
python tools\descomprimir.py COMBIN.DAT
```

Crea `STUB_out` y `COMBIN_out` junto al archivo de entrada, con cada stream como un archivo `.bin` y el ejecutable del juego como `..._juego.exe`. **Esas carpetas contienen datos del juego: no las subas nunca.**

## 5. El ejecutable del juego (provisional)

Los nombres de abajo son suposiciones a partir de leer el código decompilado.

- `start` limpia dos zonas de memoria y llama a la función de entrada en `0x80046018`. Esa función hace algo de inicialización y llama a `0x80019D24` y al **bucle principal** en `0x8001B08C`.
- **Bucle principal (`0x8001B08C`).** Se repite sin parar: comprueba si hay que salir (`0x8001A268`), prepara el modo actual (`0x8001ACEC`) y, una vez por fotograma, ejecuta la función del modo actual.
- **Modos de juego.** El modo actual es un número guardado en memoria. La función que lo cambia (`0x8001A1E4`) acepta valores del 1 al 18 y cierra el juego con un error con cualquier otro. El bucle tiene funciones para los modos 10, 11, 13, 14 y 15.
- **Preparación del modo (`0x8001ACEC`).** Al arrancar, el juego está en el modo 3, que pasa al modo 11 y fija dos rutinas (`0x8001B998` y `0x8003E9BC`). El modo 5 pasa al 9, y los modos 8 y 16 pasan al 11 tras su propia preparación. Los demás modos no se aceptan aquí.
- **Modo 11 (`0x8001AEEC`)** parece el fotograma principal de la partida: inicializa el generador de números aleatorios con un contador de fotogramas y llama a las rutinas fijadas antes mediante punteros a función.
- **`0x8001B998`** recorre una lista de objetos del juego y ejecuta las funciones por objeto `0x80010BC8` y `0x8001E678` en cada uno de los activos. También tiene contadores de tiempo, probablemente restos de depuración.

Aún se desconoce qué es cada número de modo (menú, nivel, vídeo...) y cómo dibuja la segunda rutina (`0x8003E9BC`).

## 6. Por qué importa para el port

El framework recompila el cargador por adelantado. El código descomprimido del juego se carga durante la ejecución, así que se captura y se compila mientras juegas. Conocer el formato de los archivos permite inspeccionar ese código en Ghidra, por ejemplo para preparar mejores listas de funciones (`seeds/`).
