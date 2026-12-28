"""Guarda áudio gerado fora (Suno, ElevenLabs, voz local) junto da receita que o repete."""
from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path

import soundfile as sf

from .limites import permitido

ORIGENS = {"suno", "elevenlabs", "voz-local"}
PEDE = {"suno": ["id", "modelo", "pedido"], "elevenlabs": ["modelo", "pedido"], "voz-local": ["modelo", "pedido", "voz"]}


def registrar(projeto: Path, nome: str, arquivo: Path, receita: Path) -> Path:
    permitido(arquivo)
    r = json.loads(permitido(receita).read_text(encoding="utf-8"))
    origem = r.get("origem")
    if origem not in ORIGENS:
        raise ValueError(f"origem precisa ser uma de {', '.join(sorted(ORIGENS))}")
    falta = [c for c in PEDE[origem] + ["plano", "pode_vender"] if r.get(c) in (None, "")]
    if origem == "elevenlabs" and r.get("tipo") == "voz":
        falta += [c for c in ("voz", "ajustes") if not r.get(c)]
    if falta:
        raise ValueError(f"falta na receita: {', '.join(falta)}")
    if not isinstance(r["pode_vender"], bool):
        raise ValueError("pode_vender precisa ser true ou false")
    if origem in ("suno", "elevenlabs") and r["pode_vender"] and "gr" in str(r["plano"]).lower()[:2]:
        raise ValueError("áudio do plano grátis não pode ser vendido, nem assinando depois: use pode_vender false")
    if not isinstance(r.get("tags", []), list):
        raise ValueError('tags precisa ser uma lista, como ["vila", "calma"]')
    pasta = permitido(Path(projeto) / "assets" / nome)
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / (nome + Path(arquivo).suffix.lower())
    if destino.exists():
        raise ValueError(f"já existe {destino}. Use outro nome, como {nome}_2")
    shutil.copyfile(arquivo, destino)
    r.update(titulo=r.get("titulo", nome), segundos=round(sf.info(destino).duration, 3), guardado=date.today().isoformat(),
             licenca="pode vender" if r["pode_vender"] else "rascunho, não pode vender")
    (pasta / f"{nome}.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return destino
