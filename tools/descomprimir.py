#!/usr/bin/env python3
# -*- coding: utf-8 -*-
#
# descomprimir.py  --  part of QuackAttack / parte de QuackAttack
# https://github.com/Wasongas/QuackAttack
#
# Copyright 2026 WasR
# Licensed under the PolyForm Noncommercial License 1.0.0 (see LICENSE).
# Licenciado bajo la PolyForm Noncommercial License 1.0.0 (ver LICENSE).
#
# ---------------------------------------------------------------------------
# EN: Decompresses COMBIN.DAT and STUB.ICD from Donald Duck: Quack Attack
#     (PS1, SLES-03099) and rebuilds the game's PS-X EXE.
#
#     This script contains NO game data. It only implements the container
#     format and an LZO1X decoder, and it works on files from YOUR OWN legally
#     obtained copy of the game. Its output comes from your disc: never commit
#     or distribute it (*_out/, *.exe, *.bin). Unofficial fan project, not
#     affiliated with or endorsed by Disney, Ubisoft or Sony.
# 
#     The LZO1X decoder is an original implementation written for this
#     project from the public format description and the game's own loader
#     routine; no third-party code was copied.
#
#     Format (taken from the loader routine FUN_801eff8c):
#       Each "stream" is a series of blocks and ends with 4 zero bytes.
#       Each block: [uncompressed size: u32 LE][compressed size: u32 LE][data]
#       If compressed < uncompressed, the data is LZO1X-compressed;
#       otherwise it is stored as is.
#
#     Usage:  python descomprimir.py STUB.ICD
#             python descomprimir.py COMBIN.DAT
#
# ES: Descomprime COMBIN.DAT y STUB.ICD de Donald Duck: Quack Attack
#     (PS1, SLES-03099) y reconstruye el PS-X EXE del juego.
#
#     Este script NO contiene datos del juego. Solo implementa el formato
#     contenedor y un decodificador LZO1X, y trabaja con archivos de TU PROPIA
#     copia obtenida legalmente. Lo que produce sale de tu disco: nunca lo
#     subas ni lo distribuyas (*_out/, *.exe, *.bin). Proyecto de fans no
#     oficial, sin relacion con Disney, Ubisoft ni Sony.
#
#     El decodificador LZO1X es una implementacion propia escrita para este
#     proyecto a partir de la descripcion publica del formato y de la rutina
#     del cargador del juego; no se ha copiado codigo de terceros.
#
#     Formato (sacado de la funcion FUN_801eff8c del cargador):
#       Cada "stream" es una serie de bloques y termina con 4 bytes a cero.
#       Cada bloque: [tamano descomprimido: 4 bytes][tamano comprimido: 4 bytes][datos]
#       Si comprimido < descomprimido, los datos estan comprimidos con LZO1X.
#       Si no, estan guardados tal cual.
#
#     Uso:  python descomprimir.py STUB.ICD
#           python descomprimir.py COMBIN.DAT
# ---------------------------------------------------------------------------

import os
import struct
import sys


def lzo1x_decompress(src):
    """Descompresor LZO1X en Python puro (equivale a FUN_801ebafc)."""
    n = len(src)
    ip = 0
    out = bytearray()
    state = 0

    if n == 0:
        raise ValueError("datos vacios")

    if src[0] > 17:
        t = src[0] - 17
        ip = 1
        out += src[ip:ip + t]
        ip += t
        state = 4 if t >= 4 else t

    while True:
        if ip >= n:
            raise ValueError("el bloque termina antes de tiempo")
        t = src[ip]
        ip += 1

        if t >= 64:
            length = (t >> 5) + 1
            dist = ((t >> 2) & 7) + (src[ip] << 3) + 1
            ip += 1
            nstate = t & 3
        elif t >= 32:
            length = t & 31
            if length == 0:
                while src[ip] == 0:
                    length += 255
                    ip += 1
                length += 31 + src[ip]
                ip += 1
            length += 2
            v = src[ip] | (src[ip + 1] << 8)
            ip += 2
            dist = (v >> 2) + 1
            nstate = v & 3
        elif t >= 16:
            length = t & 7
            if length == 0:
                while src[ip] == 0:
                    length += 255
                    ip += 1
                length += 7 + src[ip]
                ip += 1
            length += 2
            v = src[ip] | (src[ip + 1] << 8)
            ip += 2
            dist = ((t & 8) << 11) + (v >> 2)
            nstate = v & 3
            if dist == 0:
                break  # marca de fin
            dist += 0x4000
        else:
            if state == 0:
                length = t
                if length == 0:
                    while src[ip] == 0:
                        length += 255
                        ip += 1
                    length += 15 + src[ip]
                    ip += 1
                length += 3
                out += src[ip:ip + length]
                ip += length
                state = 4
                continue
            h = src[ip]
            ip += 1
            if state == 4:
                length = 3
                dist = (t >> 2) + (h << 2) + 2049
            else:
                length = 2
                dist = (t >> 2) + (h << 2) + 1
            nstate = t & 3

        start = len(out) - dist
        if start < 0:
            raise ValueError("referencia fuera de rango")
        if dist >= length:
            out += out[start:start + length]
        else:
            for i in range(length):
                out.append(out[start + i])

        if nstate:
            out += src[ip:ip + nstate]
            ip += nstate
        state = nstate

    return bytes(out)


def leer_streams(data):
    """Recorre el archivo y devuelve la lista de streams descomprimidos."""
    pos = 0
    streams = []
    n = len(data)
    while pos + 4 <= n:
        inicio = pos
        partes = []
        ok = True
        while True:
            if pos + 4 > n:
                ok = False
                break
            usize = struct.unpack_from("<I", data, pos)[0]
            if usize == 0:
                pos += 4
                break
            if pos + 8 > n:
                ok = False
                break
            csize = struct.unpack_from("<I", data, pos + 4)[0]
            pos += 8
            if csize == 0 or pos + csize > n:
                print("  Bloque raro en el offset %X (tamanos %d / %d)." % (pos - 8, usize, csize))
                ok = False
                break
            trozo = data[pos:pos + csize]
            if csize < usize:
                try:
                    res = lzo1x_decompress(trozo)
                except Exception as e:
                    print("  Error al descomprimir el bloque del offset %X: %s" % (pos - 8, e))
                    ok = False
                    break
                if len(res) != usize:
                    print("  AVISO: el bloque del offset %X dio %d bytes y se esperaban %d." % (pos - 8, len(res), usize))
            else:
                res = trozo
            partes.append(res)
            pos += csize
        if not ok:
            print("  Me paro en el offset %X." % inicio)
            break
        streams.append((inicio, b"".join(partes)))
        # Si lo que queda es solo relleno de ceros, terminamos.
        if not any(data[pos:pos + 64]):
            break
    return streams


def main():
    if len(sys.argv) < 2:
        print("Uso: python descomprimir.py ARCHIVO")
        return
    ruta = sys.argv[1]
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    carpeta = os.path.join(os.path.dirname(os.path.abspath(ruta)), nombre + "_out")
    os.makedirs(carpeta, exist_ok=True)

    with open(ruta, "rb") as f:
        data = f.read()
    print("Archivo: %s (%d bytes)" % (ruta, len(data)))
    print("Primeros bytes:", data[:16].hex(" "))

    streams = leer_streams(data)
    print("Streams encontrados: %d" % len(streams))
    for i, (inicio, s) in enumerate(streams):
        destino = os.path.join(carpeta, "%s_stream%02d.bin" % (nombre, i))
        with open(destino, "wb") as f:
            f.write(s)
        marca = "  <-- empieza con PS-X EXE" if s[:8] == b"PS-X EXE" else ""
        print("  stream %d: offset %X, %d bytes%s" % (i, inicio, len(s), marca))

    # Armar el ejecutable: cabecera (PS-X EXE, 2048 bytes) + el stream siguiente.
    for i, (inicio, s) in enumerate(streams):
        if s[:8] == b"PS-X EXE" and len(s) == 0x800 and i + 1 < len(streams):
            exe = s + streams[i + 1][1]
            destino = os.path.join(carpeta, "%s_juego.exe" % nombre)
            with open(destino, "wb") as f:
                f.write(exe)
            pc, gp, dest, tam = struct.unpack_from("<IIII", s, 0x10)
            print("")
            print("Ejecutable creado: %s (%d bytes)" % (destino, len(exe)))
            print("  PC inicial: %08X   direccion de carga: %08X   tamano del codigo: %X" % (pc, dest, tam))
            break
    else:
        print("")
        print("No pude armar el ejecutable (no encontre cabecera + cuerpo).")

    print("")
    print("Archivos guardados en: %s" % carpeta)


if __name__ == "__main__":
    main()
