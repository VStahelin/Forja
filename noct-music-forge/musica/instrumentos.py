"""Banco de instrumentos: lê o índice e escolhe a gravação certa para cada nota."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf

TAXA = 44100


class Instrumento:
    def __init__(self, pasta: Path):
        self.pasta, self.nome = pasta, pasta.name
        self.info = json.loads((pasta / "instrumento.json").read_text(encoding="utf-8"))
        self._voltas: dict = {}

    @property
    def percussao(self) -> bool:
        return self.info["tipo"] == "percussao"

    def articulacao(self, nome: str | None, duracao: float) -> tuple[str, list[dict]]:
        arts = self.info["articulacoes"]
        if nome is None:
            nome = "curta" if "curta" in arts and duracao < 0.16 else next(iter(arts))
        if nome not in arts:
            raise ValueError(f"{self.nome} não tem {nome!r}. Tem: {', '.join(arts)}")
        return nome, arts[nome]

    def extensao(self, art: str | None = None) -> tuple[float, float]:
        ms = [a["midi"] for a in self.articulacao(art, 1)[1]]
        return min(ms), max(ms)

    def escolhe(self, art: str | None, midi: int | None, forca: float, duracao: float) -> tuple[dict, str]:
        nome, amostras = self.articulacao(art, duracao)
        if midi is not None:
            perto = min(abs(a["midi"] - midi) for a in amostras)
            amostras = [a for a in amostras if abs(a["midi"] - midi) <= perto + 0.5]
        alvo = min((abs(a["forca"] - forca), a["forca"]) for a in amostras)[1]
        amostras = [a for a in amostras if a["forca"] == alvo]
        # Alterna as gravações da mesma nota, para a repetição não soar de máquina.
        chave = (nome, midi, alvo)
        i = self._voltas[chave] = self._voltas.get(chave, -1) + 1
        return amostras[i % len(amostras)], nome

    @lru_cache(maxsize=None)
    def som(self, arquivo: str) -> np.ndarray:
        x, taxa = sf.read(self.pasta / arquivo, dtype="float32", always_2d=True)
        if taxa != TAXA:
            raise ValueError(f"{arquivo}: {taxa} Hz, esperado {TAXA}")
        return x if x.shape[1] == 2 else np.repeat(x, 2, axis=1)


class Banco:
    """Junta as pastas de instrumentos: as gravações e os que a Forja cria por código."""

    def __init__(self, *pastas: Path):
        self.pastas, self._abertos = [Path(p) for p in pastas], {}

    def _onde(self) -> dict[str, Path]:
        return {p.parent.name: p.parent for raiz in reversed(self.pastas) for p in raiz.glob("*/instrumento.json")}

    def nomes(self) -> list[str]:
        return sorted(self._onde())

    def __getitem__(self, nome: str) -> Instrumento:
        if nome not in self._abertos:
            onde = self._onde()
            if nome not in onde:
                raise ValueError(f"Não existe o instrumento {nome!r}. Tem: {', '.join(sorted(onde))}")
            self._abertos[nome] = Instrumento(onde[nome])
        return self._abertos[nome]
