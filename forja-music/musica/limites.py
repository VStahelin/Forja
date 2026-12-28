"""Recusa caminhos da Forja original, inclusive os escritos dentro de lotes, cenas e receitas.

Mesma regra de hub/ambiente.mjs, que confere só o que foi digitado no comando."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def _protegidas() -> list[Path]:
    casas = {Path(c) for c in (os.environ.get("USERPROFILE"), os.environ.get("HOME"), os.path.expanduser("~")) if c}
    fixas = [p for casa in casas for p in (casa / ".forja", casa / ".codex" / "worktrees")] + [RAIZ.parent / "forja de assets"]
    # Só acrescenta. As fixas não podem ser retiradas.
    return [p.resolve() for p in [*fixas, *map(Path, json.loads(os.environ.get("FORJA_PROTEGIDAS") or "[]"))]]


def _norma(p: Path) -> str:
    return os.path.normcase(str(p)).removeprefix("\\\\?\\")


def permitido(caminho) -> Path:
    """Devolve o caminho, ou recusa se ele cair na original mesmo por link, '..' ou outra grafia."""
    alvo = _norma(Path(caminho).resolve())
    for pasta in map(_norma, _protegidas()):
        if alvo == pasta or alvo.startswith(pasta.rstrip("\\/") + os.sep):
            raise ValueError(f"esta Forja não usa os dados da instalação original: {caminho}")
    return Path(caminho)


def nome_simples(nome, onde: str) -> str:
    """Nome que vira arquivo: sem pasta, unidade ou nome reservado do Windows."""
    if not isinstance(nome, str) or not re.fullmatch(r"[^\W_][\w .-]{0,79}", nome) or nome[-1] in " ." \
            or re.fullmatch(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", nome, re.I):
        raise ValueError(f"{onde}: nome inválido {nome!r}. Use letras, números, espaço, ponto, _ e -")
    return nome
