"""Simula a música por gatilhos: lê a tabela de uma cutscene e monta o que o jogo tocaria."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from .editar import gravar, ler
from .instrumentos import TAXA
from .render import TETO, curva_limite, db


def _arquivo(pasta: Path, nome: str, camada: str | None = None) -> np.ndarray:
    a = pasta / nome / f"{nome}{f'__{camada}' if camada else ''}.ogg"
    if not a.is_file():
        raise ValueError(f"Não achei {a.name}. Gere com: audio tocar <jogo> {nome}")
    x = ler(a)
    return x if x.shape[1] == 2 else np.repeat(x, 2, axis=1)


def _camadas(pasta: Path, nome: str) -> list[str]:
    return sorted(a.stem.split("__")[1] for a in (pasta / nome).glob(f"{nome}__*.ogg"))


def _rampa(n: int, pontos: list[tuple[float, float]]) -> np.ndarray:
    t, v = zip(*pontos)
    return np.interp(np.arange(n) / TAXA, t, v)[:, None]


def simular(tabela: Path, pasta: Path, saida: Path) -> float:
    """Mistura as cenas em sequência, sem falas nem efeitos. Devolve a duração em segundos."""
    partes = []
    for cena in json.loads(tabela.read_text(encoding="utf-8"))["cenas"]:
        n = round(cena["segundos"] * TAXA)
        y = np.zeros((n, 2))
        eventos = sorted(cena["gatilhos"], key=lambda e: e["em"])
        trocas = [e for e in eventos if "clima" in e or "calar" in e]
        for i, e in enumerate(trocas):
            if "clima" not in e:
                continue
            fim = trocas[i + 1] if i + 1 < len(trocas) else {"em": cena["segundos"], "fade": .05}
            ini, dura = round(e["em"] * TAXA), fim["em"] + fim["fade"] - e["em"]
            m = min(n - ini, round(dura * TAXA))
            volume = _rampa(m, [(0, 0), (e["fade"], 1), (max(e["fade"], dura - fim["fade"]), 1), (max(e["fade"], dura) + 1e-3, 0)])
            nomes = _camadas(pasta, e["clima"])
            pedidas = set(e.get("sem", [])) | {k[v] for k in eventos for v in ("liga", "desliga")
                                               if v in k and e["em"] <= k["em"] < fim["em"]}
            if sobra := pedidas - set(nomes):
                raise ValueError(f"{cena['cena']}, {e['em']} s: {e['clima']} não tem a camada {', '.join(sobra)}. Tem {', '.join(nomes)}")
            for camada in nomes:
                nivel = 0.0 if camada in e.get("sem", []) else 1.0
                pontos = [(0, nivel)]
                for k in eventos:
                    alvo = 1.0 if k.get("liga") == camada else 0.0 if k.get("desliga") == camada else None
                    if alvo is not None and e["em"] <= k["em"] < fim["em"]:
                        pontos += [(k["em"] - e["em"], nivel), (k["em"] - e["em"] + k["fade"], alvo)]
                        nivel = alvo
                x = _arquivo(pasta, e["clima"], camada)
                y[ini:ini + m] += np.take(x, np.arange(m), axis=0, mode="wrap") * volume * _rampa(m, pontos)
        for e in eventos:
            if "golpe" in e:
                x, ini = _arquivo(pasta, e["golpe"]), round(e["em"] * TAXA)
                x = x[:n - ini]
                y[ini:ini + len(x)] += x * db(e.get("volume", 0))
        partes.append(y)
    y = np.concatenate(partes)
    y *= curva_limite(y, TETO).reshape(-1, 1)
    gravar(saida, y)
    return len(y) / TAXA
