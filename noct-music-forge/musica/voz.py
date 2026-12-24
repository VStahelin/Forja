"""Fala com o Kokoro, uma IA local que roda sem placa de vídeo, seguindo a direção de cada frase."""
from __future__ import annotations

import hashlib
import os
import re
import urllib.request
from pathlib import Path

import numpy as np

from .instrumentos import TAXA

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
ARQUIVOS = {"kokoro-v1.0.onnx": "7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5", "voices-v1.0.bin": "bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d"}
VOZES = {"pt-br": ["pm_alex", "pm_santa", "pf_dora"], "en-us": ["am_michael", "am_fenrir", "af_heart", "bm_george"],
         "es": ["em_alex", "em_santa", "ef_dora"], "ja": ["jm_kumo", "jf_alpha"]}
# Personagem = voz + velocidade + tratamento (as mudanças são as mesmas do comando editar).
PERSONAGENS = {
    "grandalhao": dict(voz="pm_santa", velocidade=1.0, tratamento={"tom": -2.5, "velocidade": 1.12, "graves": 3, "sujeira": .12, "sala": ["taverna", .12]}),
    "aldeao": dict(voz="pm_alex", velocidade=1.0, tratamento={"sala": ["aberto", .1]}),
    "aldea": dict(voz="pf_dora", velocidade=1.0, tratamento={"sala": ["aberto", .1]}),
    "goblin": dict(voz="pm_alex", velocidade=1.15, tratamento={"tom": 5, "velocidade": .85, "sujeira": .35, "corta_graves": 220}),
    "ogro": dict(voz="pm_santa", velocidade=.9, tratamento={"tom": -6, "velocidade": 1.25, "graves": 5, "sujeira": .3, "sala": ["salao", .12]}),
    "rei": dict(voz="pm_santa", velocidade=.88, tratamento={"tom": -1, "sala": ["salao", .25]}),
}


def pasta_modelo() -> Path:
    raiz = Path(__file__).resolve().parents[2]
    return Path(os.environ.get("FORGE_VOZ") or raiz / ".runtime" / "voz-kokoro")


def instalar() -> Path:
    destino = pasta_modelo()
    destino.mkdir(parents=True, exist_ok=True)
    for nome, certo in ARQUIVOS.items():
        f = destino / nome
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != certo:
            print(f"Baixando {nome}…")
            parte = f.with_suffix(".parte")
            urllib.request.urlretrieve(BASE + nome, parte)
            if hashlib.sha256(parte.read_bytes()).hexdigest() != certo:
                parte.unlink()
                raise ValueError(f"{nome} chegou diferente do esperado. Nada foi instalado")
            parte.replace(f)
    return destino


def abrir():
    """O modelo pronto para falar. Também é usado pelo canto."""
    from .direcao import _world
    try:
        _world()
        from kokoro_onnx import Kokoro
    except ImportError:
        raise ValueError("falta a voz local. Rode: pip install -r noct-music-forge/requirements-voz.txt") from None
    pasta = pasta_modelo()
    if not all((pasta / a).exists() for a in ARQUIVOS):
        raise ValueError("falta o modelo de voz. Rode: npm run forge -- audio instalar-voz")
    return Kokoro(str(pasta / "kokoro-v1.0.onnx"), str(pasta / "voices-v1.0.bin"))


def falar_ia(texto: str, personagem: str | None = None, voz: str | None = None, idioma: str | None = None, velocidade: float | None = None,
             dirigida: bool = True) -> tuple[np.ndarray, dict]:
    """Fala um texto, ou uma ficha .json de direção, e aplica o tratamento do personagem. Devolve o som e a receita para repetir."""
    from scipy.signal import resample_poly

    from .direcao import dirigir, ler_ficha
    from .editar import aplicar
    ficha = ler_ficha(texto)
    personagem = personagem or ficha.get("personagem")
    if personagem and personagem not in PERSONAGENS:
        raise ValueError(f"personagem desconhecido: {personagem}. Use {', '.join(PERSONAGENS)}")
    p = PERSONAGENS.get(personagem, {})
    voz = voz or ficha.get("voz") or p.get("voz", "pm_alex")
    idioma = idioma or ficha.get("idioma", "pt-br")
    velocidade, trat = velocidade or p.get("velocidade", 1.0), p.get("tratamento", {})
    k, pedacos, taxa = abrir(), [], 24000
    for i, f in enumerate(ficha["frases"] if dirigida else [{"texto": " ".join(f["texto"] for f in ficha["frases"])}]):
        x, taxa = k.create(f["texto"], voice=voz, speed=float(np.clip(velocidade * f.get("ritmo", 1), .5, 2)), lang=idioma)
        x = np.asarray(x, dtype=float)
        if dirigida:
            fonemas = k.tokenizer.phonemize(f["texto"], idioma)
            depois = len(re.findall(r"[aeiouyɐɛɔɪʊæəɨ]+", fonemas.rsplit("ˈ", 1)[-1])) - 1 if "ˈ" in fonemas else 0
            x = dirigir(x, taxa, f, max(0, min(2, depois)))
            vivo = np.flatnonzero(np.abs(x) > np.abs(x).max() * .01)
            x = x[vivo[0]:vivo[-1] + 1] * 10 ** (f["volume"] / 20)
            if i < len(ficha["frases"]) - 1:
                x = np.concatenate([x, np.zeros(int(f["pausa"] * taxa))])
        pedacos.append(x)
    y = resample_poly(np.concatenate(pedacos), 147, 80)
    y = aplicar(y[:, None], {"aparar": True, **trat, **({"lufs": -18} if len(y) > TAXA * .5 else {"pico": -3})})
    receita = {"origem": "voz-local", "tipo": "voz", "modelo": "Kokoro-82M v1.0 (kokoro-onnx)", "voz": voz, "idioma": idioma, "velocidade": velocidade,
               "pedido": " ".join(f["texto"] for f in ficha["frases"]), "personagem": personagem, "tratamento": trat,
               "direcao": ficha["frases"] if dirigida else None, "plano": "local", "pode_vender": True, "licenca_modelo": "Apache-2.0"}
    return y, receita
