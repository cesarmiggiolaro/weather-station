#!/usr/bin/env python3
"""Gera fontes_noite.h (hora de 116 px e temperatura de 44 px da tela da noite).

Redimensiona os glifos da Inter que já estão em fontes.h, então não precisa
da fonte instalada nem de bibliotecas extras. Uso: python3 ferramentas/gerar_fontes_noite.py
"""
import math
import re
import struct
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def carregar(caminho):
    """Lê as fontes VLW de um .h: {nome: {caractere: (altura, largura, dy, pixels)}}."""
    fontes = {}
    for m in re.finditer(r"const uint8_t (\w+)\[\] = \{(.*?)\};", Path(caminho).read_text(encoding="utf8"), re.S):
        b = bytes(int(x) for x in m[2].split(",") if x.strip())
        n = struct.unpack(">i", b[:4])[0]
        pos, glifos = 24 + 28 * n, {}
        for i in range(n):
            cod, h, w, _, dy, _, _ = struct.unpack(">7i", b[24 + 28 * i:52 + 28 * i])
            glifos[chr(cod)] = (h, w, dy, b[pos:pos + h * w])
            pos += h * w
        fontes[m[1]] = glifos
    return fontes


def lanczos(x):
    if x == 0:
        return 1.0
    if abs(x) >= 3:
        return 0.0
    p = math.pi * x
    return 3 * math.sin(p) * math.sin(p / 3) / (p * p)


def pesos(n_saida, origem, escala, n_entrada):
    """Para cada pixel de saída, os pixels de entrada e seus pesos. origem = início da saída, na escala nova."""
    f = min(1.0, escala)
    lista = []
    for j in range(n_saida):
        c = (origem + j + 0.5) / escala - 0.5
        ks = range(math.floor(c - 3 / f), math.ceil(c + 3 / f) + 1)
        ps = [(k, lanczos((k - c) * f)) for k in ks]
        soma = sum(p for _, p in ps)
        lista.append([(k, p / soma) for k, p in ps if 0 <= k < n_entrada])
    return lista


def redimensionar(glifo, escala):
    h, w, dy, px = glifo
    ndy = math.ceil(dy * escala)                       # mantém a linha de base no lugar exato
    nh = ndy + math.ceil((h - dy) * escala)
    nw = round(w * escala)
    ph = pesos(nw, 0, escala, w)
    pv = pesos(nh, dy * escala - ndy, escala, h)
    linhas = [[sum(px[y * w + k] * p for k, p in col) for col in ph] for y in range(h)]
    nitidez = max(1.0, escala)                         # ao ampliar, devolve a borda nítida
    saida = bytearray()
    for lin in pv:
        for x in range(nw):
            v = sum(linhas[k][x] * p for k, p in lin)
            saida.append(max(0, min(255, round((v - 127.5) * nitidez + 127.5))))
    return nh, nw, ndy, bytes(saida)


def apertar(glifo, folga):
    """Corta as colunas vazias dos lados, deixando no máximo "folga" pixels."""
    h, w, dy, px = glifo
    usadas = [x for x in range(w) if any(px[y * w + x] > 24 for y in range(h))]
    a, b = max(0, usadas[0] - folga), min(w, usadas[-1] + 1 + folga)
    return h, b - a, dy, b"".join(px[y * w + a:y * w + b] for y in range(h))


def vlw(glifos, tamanho):
    itens = sorted(glifos.items())
    sobe = max(g[2] for _, g in itens)
    desce = max(g[0] - g[2] for _, g in itens)
    b = struct.pack(">6i", len(itens), 11, tamanho, 0, sobe, desce)
    for c, (h, w, dy, _) in itens:
        b += struct.pack(">7i", ord(c), h, w, w, dy, 0, 0)
    return b + b"".join(g[3] for _, g in itens)


def main():
    f = carregar(RAIZ / "fontes.h")
    hora = {c: apertar(redimensionar(f["fonte92"][c], 116 / 92), 2) for c in "0123456789:-"}
    temp = {c: redimensionar(f["fonte92"][c], 44 / 92) for c in "0123456789-"}
    temp.update({c: redimensionar(f["fonte34"][c], 44 / 34) for c in ",°"})
    txt = ("// Fontes da tela da noite (Inter, licença SIL OFL 1.1 - https://rsms.me/inter/)\n"
           "// Gerado por ferramentas/gerar_fontes_noite.py a partir de fontes.h. Não edite.\n"
           "#pragma once\n#include <stdint.h>\n")
    for nome, glifos, tam in (("fonteHoraNoite", hora, 116), ("fonteTempNoite", temp, 44)):
        b = vlw(glifos, tam)
        txt += f"\n// {tam}px - {len(b)} bytes\nstatic const uint8_t {nome}[] = {{\n"
        txt += "".join(",".join(map(str, b[i:i + 32])) + ",\n" for i in range(0, len(b), 32)) + "};\n"
        print(nome, len(b), "bytes")
    (RAIZ / "fontes_noite.h").write_text(txt, encoding="utf8")


if __name__ == "__main__":
    main()
