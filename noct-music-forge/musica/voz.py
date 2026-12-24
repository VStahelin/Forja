"""Fala com o Kokoro, uma IA local que roda sem placa de vídeo. Serve de rascunho: não atua nem segue direção."""
from __future__ import annotations

import hashlib
import os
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
    """O modelo pronto para falar."""
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        raise ValueError("falta a voz local. Rode: pip install -r noct-music-forge/requirements-voz.txt") from None
    pasta = pasta_modelo()
    if not all((pasta / a).exists() for a in ARQUIVOS):
        raise ValueError("falta o modelo de voz. Rode: npm run forge -- audio instalar-voz")
    return Kokoro(str(pasta / "kokoro-v1.0.onnx"), str(pasta / "voices-v1.0.bin"))


def falar_ia(texto: str, personagem: str | None = None, voz: str | None = None, idioma: str | None = None, velocidade: float | None = None) -> tuple[np.ndarray, dict]:
    """Fala um texto, ou o texto de uma ficha .json, e aplica o tratamento do personagem. Devolve o som e a receita para repetir."""
    from scipy.signal import resample_poly

    from .direcao import ler_ficha
    from .editar import aplicar
    ficha = ler_ficha(texto)
    personagem = personagem or ficha.get("personagem")
    if personagem and personagem not in PERSONAGENS:
        raise ValueError(f"personagem desconhecido: {personagem}. Use {', '.join(PERSONAGENS)}")
    p = PERSONAGENS.get(personagem, {})
    voz = voz or ficha.get("voz") or p.get("voz", "pm_alex")
    idioma = idioma or ficha.get("idioma", "pt-br")
    velocidade, trat = velocidade or p.get("velocidade", 1.0), p.get("tratamento", {})
    texto = " ".join(f["texto"] for f in ficha["frases"])
    x, _ = abrir().create(texto, voice=voz, speed=velocidade, lang=idioma)
    y = resample_poly(np.asarray(x, dtype=float), 147, 80)
    y = aplicar(y[:, None], {"aparar": True, **trat, **({"lufs": -18} if len(y) > TAXA * .5 else {"pico": -3})})
    receita = {"origem": "voz-local", "tipo": "voz", "modelo": "Kokoro-82M v1.0 (kokoro-onnx)", "voz": voz, "idioma": idioma, "velocidade": velocidade,
               "pedido": texto, "personagem": personagem, "tratamento": trat, "plano": "local", "pode_vender": True, "licenca_modelo": "Apache-2.0"}
    return y, receita
