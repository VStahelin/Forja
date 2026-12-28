"""Recusa caminhos de outra Forja, inclusive os escritos dentro de lotes, cenas e receitas.

Mesma regra de hub/ambiente.mjs, que confere só o que foi digitado no comando."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def _protegidas() -> list[Path]:
    casas = {Path(c) for c in (os.environ.get("USERPROFILE"), os.environ.get("HOME"), os.path.expanduser("~")) if c}
    fixas = [p for casa in casas for p in (casa / ".forja", casa / ".codex" / "worktrees")]
    # Só acrescenta. As fixas não podem ser retiradas.
    todas = [p.resolve() for p in [*fixas, *map(Path, json.loads(os.environ.get("FORJA_PROTEGIDAS") or "[]"))]]
    return [p for p in todas if not RAIZ.is_relative_to(p)]


def _de_outra(alvo: Path) -> bool:
    """A Forja mais próxima acima do caminho é reconhecida pelo conteúdo, com qualquer nome de pasta."""
    for pasta in (alvo, *alvo.parents):
        if all((pasta / nome).exists() for nome in ("hub/workspace.mjs", "forja-2d", "forja-3d")):
            return _norma(pasta) != _norma(RAIZ)
    return False


def _norma(p: Path) -> str:
    return os.path.normcase(str(p)).removeprefix("\\\\?\\")


def permitido(caminho) -> Path:
    """Devolve o caminho, ou recusa se ele cair em outra Forja mesmo por link, '..' ou outra grafia."""
    real = Path(caminho).resolve()
    alvo = _norma(real)
    if _de_outra(real) or any(alvo == p or alvo.startswith(p.rstrip("\\/") + os.sep) for p in map(_norma, _protegidas())):
        raise ValueError(f"esta Forja não usa os dados de outra instalação: {caminho}")
    return Path(caminho)


def nome_simples(nome, onde: str) -> str:
    """Nome que vira arquivo: sem pasta, unidade ou nome reservado do Windows."""
    if not isinstance(nome, str) or not re.fullmatch(r"[^\W_][\w .-]{0,79}", nome) or nome[-1] in " ." \
            or re.fullmatch(r"(con|prn|aux|nul|com\d|lpt\d)(\..*)?", nome, re.I):
        raise ValueError(f"{onde}: nome inválido {nome!r}. Use letras, números, espaço, ponto, _ e -")
    return nome
