"""Exporta a partitura em MIDI, para abrir num editor ou mandar para o Suno tocar."""
from __future__ import annotations

import struct
from pathlib import Path

from .partitura import Musica

DIV = 480
# Programa General MIDI mais parecido com cada instrumento da Forja.
PROGRAMA = {"flauta_doce_soprano": 74, "flauta_doce_contralto": 74, "flauta_doce_tenor": 74, "flauta_doce_baixo": 74,
            "orgao_renascenca": 19, "harpa": 46, "cordas_dedilhadas": 24, "salterio": 15, "salterio_arco": 110, "cravo": 6,
            "sinos": 14, "violinos": 48, "violas": 48, "violoncelos": 48, "contrabaixo": 43, "violino_solo": 40,
            "trompa": 60, "trombone": 57}
GOLPE = {("adufe", "grave"): 41, ("adufe", "agudo"): 45, ("adufe", "abafado"): 47, ("adufe", "mao"): 43,
         ("darbuca", "g1"): 64, ("darbuca", "g2"): 63, ("darbuca", "g3"): 62, ("darbuca", "g4"): 62,
         ("bumbo", "normal"): 36, ("caixa_de_corda", "grave"): 38, ("caixa_de_corda", "esteira"): 40,
         ("pandeiro", "normal"): 54, ("pandeiro", "chacoalho"): 70}


def _var(v: int) -> bytes:
    saida = [v & 127]
    while v := v >> 7:
        saida.append(v & 127 | 128)
    return bytes(reversed(saida))


def _pedaco(eventos: list[tuple[int, int, bytes]]) -> bytes:
    corpo, antes = b"", 0
    for t, _, dados in sorted(eventos, key=lambda e: e[:2]):
        corpo += _var(t - antes) + dados
        antes = t
    corpo += b"\0\xff\x2f\0"
    return b"MTrk" + struct.pack(">I", len(corpo)) + corpo


def salvar(m: Musica, caminho: Path) -> None:
    cima, baixo = (int(x) for x in m.compasso.split("/"))
    meta = [(0, 0, b"\xff\x51\x03" + int(6e7 / m.bpm).to_bytes(3, "big")),
            (0, 0, b"\xff\x58\x04" + bytes([cima, baixo.bit_length() - 1, 24, 8]))]
    pedacos, livres = [_pedaco(meta)], [c for c in range(16) if c != 9]
    melodicas = 0
    for t in m.trilhas:
        perc = any(e.midi is None for e in t.eventos)
        canal = 9 if perc else livres[melodicas % len(livres)]
        nome = t.nome.encode()
        ev = [(0, 0, b"\xff\x03" + _var(len(nome)) + nome)]
        if not perc:
            melodicas += 1
            ev.append((0, 0, bytes([0xC0 | canal, PROGRAMA.get(t.instrumento, 0)])))
        for e in t.eventos:
            n = e.midi if e.midi is not None else GOLPE.get((t.instrumento, e.golpe), 47)
            a, b = round(e.inicio * DIV), round((e.inicio + e.duracao * .95) * DIV)
            ev.append((a, 2, bytes([0x90 | canal, n, max(1, min(127, int(e.forca * 127)))])))
            ev.append((max(b, a + 1), 1, bytes([0x80 | canal, n, 0])))
        pedacos.append(_pedaco(ev))
    Path(caminho).write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(pedacos), DIV) + b"".join(pedacos))
