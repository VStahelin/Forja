"""Falas em inglês com atuação, pela IA local FireRedTTS3, na placa de vídeo. Uma voz inventada serve a todas as falas."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from .limites import nome_simples, permitido


def pasta_da_ia() -> tuple[Path, Path]:
    """A pasta do FireRed e o Python dela: FORGE_FIRERED ou ia-local/firered, ao lado da Forja."""
    raiz = Path(os.environ.get("FORGE_FIRERED") or Path(__file__).resolve().parents[3] / "ia-local" / "firered")
    for py in (raiz / "venv" / "Scripts" / "python.exe", raiz / "venv" / "bin" / "python"):
        if py.is_file():
            return raiz, py
    raise ValueError(f"não achei o FireRedTTS3 em {raiz}. Instale como em forja-music/docs/vozes.md ou aponte FORGE_FIRERED para a pasta dele")


def ler_lote(arquivo: Path) -> dict:
    lote = json.loads(permitido(arquivo).read_text(encoding="utf-8"))
    if lote.get("idioma") != "en":
        raise ValueError('o lote precisa de "idioma": "en". Em português esta IA sai errada: use o ElevenLabs')
    vozes = lote.get("vozes") or {}
    for nome, v in vozes.items():
        nome_simples(nome, "voz")
        if not v.get("texto") or not (v.get("descricao") or v.get("audio")):
            raise ValueError(f'a voz {nome} precisa de "texto" e de "descricao" (voz nova) ou "audio" (gravação com esse texto)')
        if v.get("audio"):
            v["audio"] = str((Path(arquivo).resolve().parent / v["audio"]).resolve())
            if not permitido(v["audio"]).is_file():
                raise ValueError(f"não achei o áudio da voz {nome}: {v['audio']}")
    # O id vira nome de arquivo dentro da pasta de saída.
    ids = [nome_simples(f["id"], "fala") for f in lote.get("falas", [])]
    for s in [*lote.get("sementes", []), *(s for f in lote.get("falas", []) for s in f.get("sementes", []))]:
        if type(s) is not int:
            raise ValueError(f"a semente {s!r} precisa ser um número inteiro")
    if len({i.casefold() for i in ids}) != len(ids):
        raise ValueError("há falas com o mesmo id no lote")
    for f in lote.get("falas", []):
        if f.get("voz") not in vozes:
            raise ValueError(f"a fala {f['id']} usa a voz {f.get('voz')}, que não está em \"vozes\"")
        if re.search(r"\d|\[", f["texto"]):
            raise ValueError(f"a fala {f['id']} tem número ou marca entre colchetes: escreva o número por extenso e passe a emoção pela voz")
    return lote


def atuar(arquivo: Path, saida: Path) -> dict:
    """Gera o lote em WAV e devolve o resultado por fala. Rodar de novo continua de onde parou."""
    lote, (raiz, py) = ler_lote(arquivo), pasta_da_ia()
    permitido(saida).mkdir(parents=True, exist_ok=True)
    pedido = saida / "lote.json"
    pedido.write_text(json.dumps(lote, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    r = subprocess.run([str(py), str(Path(__file__).with_name("firered.py")), str(raiz), str(pedido), str(saida)],
                       env={**os.environ, "PYTHONUTF8": "1"})
    if r.returncode:
        raise ValueError("o FireRedTTS3 parou. Se faltou memória na placa, feche jogos e o Godot e rode de novo: ele continua de onde parou")
    feito = saida / "resultado.json"
    return json.loads(feito.read_text(encoding="utf-8")) if feito.exists() else {}
