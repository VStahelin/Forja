"""Fala atuada com o VoxCPM2, uma IA que roda na placa de vídeo e recebe a direção antes de gerar."""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

MODELO = "openbmb/VoxCPM2"


def programa() -> Path:
    """O voxcpm instalado: FORGE_VOXCPM, a pasta .runtime da Forja ou o PATH."""
    raiz = Path(__file__).resolve().parents[2] / ".runtime" / "voxcpm"
    lugares = [os.environ.get("FORGE_VOXCPM"), raiz / "Scripts" / "voxcpm.exe", raiz / "bin" / "voxcpm", shutil.which("voxcpm")]
    for lugar in lugares:
        if lugar and Path(lugar).is_file():
            return Path(lugar)
    raise ValueError("falta o VoxCPM2. Instale como em noct-music-forge/docs/vozes.md ou aponte FORGE_VOXCPM para o voxcpm.exe")


def comando(ficha: dict, saida: Path, semente: int, referencia: Path | None = None) -> list[str]:
    if not ficha.get("quem"):
        raise ValueError('a ficha precisa de "quem": idade, timbre, ritmo e como termina as frases. É o que mais muda a atuação')
    texto = " ".join(f["texto"] for f in ficha["frases"])
    c = [str(programa()), "clone" if referencia else "design", "--text", texto, "--control", ficha["quem"], "--seed", str(semente), "--output", str(saida)]
    return c + (["--reference-audio", str(referencia)] if referencia else [])


def atuar(ficha: dict, semente: int = 42, referencia: Path | None = None) -> tuple[np.ndarray, dict]:
    """Gera a fala inteira de uma vez. Com referência, mantém a voz de uma fala já aprovada."""
    from .editar import aplicar, ler
    if referencia and not Path(referencia).is_file():
        raise ValueError(f"não achei a voz de referência {referencia}")
    with tempfile.TemporaryDirectory() as pasta:
        bruto = Path(pasta) / "fala.wav"
        r = subprocess.run(comando(ficha, bruto, semente, referencia), capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode or not bruto.is_file():
            fim = (r.stderr or r.stdout).strip()[-600:]
            dica = " A placa ficou sem memória: feche jogos e o Godot e tente de novo." if "out of memory" in fim.lower() else ""
            raise ValueError(f"o VoxCPM2 falhou.{dica}\n{fim}")
        x = ler(bruto)
    y = aplicar(x, {"aparar": True, "lufs": -18} if len(x) > 22050 else {"aparar": True, "pico": -3})
    receita = {"origem": "voz-local", "tipo": "voz", "modelo": MODELO, "voz": ficha["quem"], "semente": semente,
               "referencia": Path(referencia).name if referencia else None, "pedido": " ".join(f["texto"] for f in ficha["frases"]),
               "direcao": ficha["frases"], "plano": "local", "pode_vender": True, "licenca_modelo": "Apache-2.0"}
    if ficha.get("titulo"):
        receita["titulo"] = ficha["titulo"]
    return y, receita
