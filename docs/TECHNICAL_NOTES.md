# Technical notes

> 🇪🇸 [Leer en español](TECHNICAL_NOTES.es.md)

Findings from analysing the Spanish release of *Donald Duck: Quack Attack* (PS1, `SLES-03099`) while building this port. These are reverse-engineering notes: **they contain no game data**, only observations about how the disc is organised. Addresses are PS1 RAM addresses.

Everything here was worked out by hand and may contain mistakes. Function names that are not in the game's own text are my guesses. Corrections are welcome.

Tools used: Ghidra with the `ghidra_psx_ldr` loader, HxD, DuckStation (to dump RAM), dumpsxiso.

## 1. The files that matter

| File | What it is |
|---|---|
| `SLES_030.99` | The boot executable. About 58 KB. It is a **small loader**, not the game. Load address `0x801E6000`, entry `0x801EB9D8` (see `game.toml`). |
| `COMBIN.DAT` | The real game, packed. |
| `STUB.ICD` | A second packed executable. Once unpacked it is about 58 KB, the same size as `SLES_030.99`, so it may be a packed copy of the loader. Not checked byte by byte. |

The loader sits high in RAM (`0x801E....`) so that the game can be unpacked low in RAM, around `0x80010000`.

## 2. The loader

The loader prints messages while it works, which makes it easy to follow. In order, it loads these files and then starts the game with `Exec`:

1. `tim` (images)
2. `vb` (sound bank)
3. `xtp`
4. `sys`
5. `pxe head` (the PS-X EXE header of the game)
6. `pxe file` (the game executable)
7. `img`

Parts 1 to 4 and 7 appear to be skipped when a "stub" flag is set; only the executable is loaded then.

Key functions (loader RAM addresses, names are descriptive guesses):

- `0x801F0A84`: the loading routine described above.
- `0x801EFF8C`: reads one packed stream (see section 3).
- `0x801EBAFC`: the decompressor (LZO1X, see section 4).

## 3. Packed file format

`COMBIN.DAT` and `STUB.ICD` are made of **streams** placed one after another, with no padding.

A stream is a series of **blocks**, followed by four zero bytes:

```
[u32 LE  uncompressed size]
[u32 LE  compressed size]
[compressed data]            <- repeated for each block
...
[u32 LE  0]                  <- end of the stream
```

- If the compressed size is **smaller** than the uncompressed size, the data is LZO1X-compressed.
- Otherwise the data is stored as is.

The first block of `STUB.ICD` is `00 08 00 00 74 00 00 00`: it unpacks to 0x800 bytes (2048, the size of a PS-X EXE header) from 0x74 bytes of data.

`COMBIN.DAT` contains **7 streams**. Following the loader's order, they are most likely:

| Stream | Content | Approx. unpacked size |
|---|---|---|
| 0 | tim | 161 KB |
| 1 | vb | 429 KB |
| 2 | xtp | 704 KB |
| 3 | sys | 1 KB |
| 4 | pxe head | 2 KB |
| 5 | pxe file | 532 KB |
| 6 | img | 962 KB |

Joining streams 4 and 5 gives a valid PS-X EXE: the game executable. `ghidra_psx_ldr` imports it directly.

## 4. LZO1X

The decompressor in the loader follows the standard LZO1X format (first byte above 17 starts with a literal run, matches of the usual M1 to M4 kinds, and an M4 match with distance 0 as the end marker). No unusual variations were noticed.

`tools/descomprimir.py` is a pure-Python implementation. It needs only Python 3:

```
python tools\descomprimir.py STUB.ICD
python tools\descomprimir.py COMBIN.DAT
```

It writes `STUB_out` and `COMBIN_out` next to the input file, with every stream as a `.bin` file and the game executable as `..._juego.exe`. **Those folders contain game data: never commit them.**

## 5. The game executable (preliminary)

Names below are guesses from reading the decompiled code.

- `start` clears two memory regions and calls the entry function at `0x80046018`. That function runs some initialisation and then calls `0x80019D24` and the **main loop** at `0x8001B08C`.
- **Main loop (`0x8001B08C`).** It repeats forever: check whether to leave (`0x8001A268`), prepare the current mode (`0x8001ACEC`), then, once per frame, run the handler for the current mode.
- **Game modes.** The current mode is a number stored in memory. The function that changes it (`0x8001A1E4`) accepts values 1 to 18 and closes the game with an error for anything else. The loop has handlers for modes 10, 11, 13, 14 and 15.
- **Mode preparation (`0x8001ACEC`).** At start-up the game is in mode 3, which moves to mode 11 and sets two routines (`0x8001B998` and `0x8003E9BC`). Mode 5 moves to mode 9, and modes 8 and 16 move to mode 11 after their own set-up. Other modes are not accepted here.
- **Mode 11 (`0x8001AEEC`)** looks like the main gameplay frame: it seeds the random generator with a frame counter, then calls the routines set above through function pointers.
- **`0x8001B998`** walks a list of game objects and runs the per-object functions `0x80010BC8` and `0x8001E678` on each active one. It also has timing counters, probably leftovers from debugging.

Still unknown: what each mode number is (menu, level, cutscene...), and how the second routine (`0x8003E9BC`) draws.

## 6. Why this matters for the port

The framework recompiles the loader ahead of time. The unpacked game code is loaded at run time, so it is captured and compiled while you play. Knowing the file format makes it possible to inspect that code in Ghidra, for example to build better function lists (`seeds/`).
