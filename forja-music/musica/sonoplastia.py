"""Integrações locais com build, recipe, fit e escuta opcional do earshot."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from .criar import COMMIT, _motor
from .editar import aplicar, gravar, ler
from .instrumentos import TAXA
from .limites import permitido


def _ler_json(p):
    if not permitido(p).is_file():
        raise ValueError(f"não achei {p}")
    return json.loads(p.read_text(encoding="utf-8-sig"))


def _destinos(a, sufixo, origem):
    p = permitido(a.saida)
    if p.suffix.lower() not in (".wav", ".flac", ".ogg"):
        raise ValueError("use .wav, .flac ou .ogg")
    arquivos = (p, p.with_suffix(sufixo), p.with_suffix(".sonoplastia.json"))
    for alvo in arquivos:
        if origem and alvo.resolve() == origem.resolve():
            raise ValueError("escolha outro nome para preservar a entrada")
        if alvo.exists() and not a.forcar:
            raise ValueError(f"já existe {alvo}. Use --forcar para substituir")
    return arquivos


def _salvar(arquivos, x, dados, ficha):
    p, modelo, registro = arquivos
    ficha.update(motor="earshot", commit=COMMIT, arquivo=p.name, dados=modelo.name)
    textos = [json.dumps(d, ensure_ascii=False, indent=1, allow_nan=False) + "\n" for d in (dados, ficha)]
    p.parent.mkdir(parents=True, exist_ok=True)
    gravar(p, aplicar(x, {"pico": -3, "entrada": 0, "saida": 0}))
    for destino, texto in zip((modelo, registro), textos):
        destino.write_text(texto, encoding="utf-8")
    print(f"{p} · {len(x)/TAXA:.2f} s · {modelo}")


def camada(som):
    """Um som do catálogo, em memória e na taxa da mesa."""
    _motor()
    import soxr
    from earshot.recipe import render
    y, _ = render({"name": "camada", "layers": [{"sound": som}]}, seed=0)
    return soxr.resample(np.asarray(y).reshape(len(y), -1), 48000, TAXA)


def construir(a):
    arquivos = _destinos(a, ".recipe.json", a.receita)
    if a.receita and a.parte:
        raise ValueError("escolha --receita ou --parte")
    if a.rodadas < 0:
        raise ValueError("rodadas não pode ser negativo")
    _motor()
    from earshot.build import build
    receita = _ler_json(a.receita) if a.receita else None
    if receita is not None and not isinstance(receita, dict):
        raise ValueError("a receita precisa ser um objeto JSON")
    with TemporaryDirectory() as pasta:
        wav = Path(pasta) / "efeito.wav"
        r = build(a.pedido, out=str(wav), recipe=receita, parts=a.parte,
                  rounds=a.rodadas, seed=a.semente, listen=False)
        dados = _ler_json(Path(r["recipe_file"]))
        resumo = r["summary"].split("next: edit")[0].rstrip()
        print(resumo.replace(wav.name + ":", str(a.saida) + ":"))
        _salvar(arquivos, ler(wav), dados, dict(pedido=a.pedido, partes=a.parte, rodadas=a.rodadas,
                semente=a.semente, licenca="Código MIT, catálogo de fontes CC0 segundo o earshot"))


def remodelar(a):
    arquivos = _destinos(a, ".modelo.json", a.entrada)
    _motor()
    import soxr
    from earshot.forge.fit import auto
    if not a.entrada.is_file():
        raise ValueError(f"não achei {a.entrada}")
    if a.entrada.suffix.lower() == ".json":
        modelo = _ler_json(a.entrada)
        if not isinstance(modelo, dict):
            raise ValueError("modelo inválido")
    else:
        x = soxr.resample(ler(a.entrada), TAXA, 48000)
        if len(x) < 2400 or not np.any(x):
            raise ValueError("use um efeito audível de pelo menos 0,05 s")
        modelo = auto.fit(x, kind=a.tipo, fast=not a.completo, clap=False)
    controles = auto.knobs_of(modelo)
    ajustes = {}
    for nome, valor in a.ajuste or []:
        if nome not in controles:
            raise ValueError(f"controle desconhecido {nome}. Use {', '.join(controles)}")
        minimo, maximo = controles[nome][0][:2]
        if not minimo <= float(valor) <= maximo:
            raise ValueError(f"{nome} aceita de {minimo} a {maximo}")
        ajustes[nome] = float(valor)
    y = auto.render(modelo, seed=a.semente, **ajustes)
    x = soxr.resample(np.asarray(y).reshape(len(y), -1), 48000, TAXA)
    print(auto.kind_of(modelo), "·", ", ".join(controles))
    _salvar(arquivos, x, modelo, dict(origem=a.entrada.name, tipo=auto.kind_of(modelo), ajustes=ajustes, controles=controles,
            semente=a.semente, licenca="Mantém as condições da gravação de origem"))


def comparar(original, versao):
    _motor()
    import soxr
    from earshot.forge.fit.quality import quality
    if not original.is_file() or not versao.is_file():
        raise ValueError("confira os dois caminhos de áudio")
    q = quality(*(soxr.resample(ler(p), TAXA, 48000) for p in (original, versao)))
    print(json.dumps(q, indent=2))
    return q


def analisar(a):
    if not a.entrada.is_file():
        raise ValueError(f"não achei {a.entrada}")
    _motor()
    from earshot import extras
    if faltam := extras.missing(*extras.LISTEN):
        raise ValueError("escuta opcional indisponível (" + ", ".join(faltam) +
                         "). Use comparar para medir sem modelos. Nada foi baixado.")
    # O comando de escuta nunca solicita download, mesmo com os extras instalados.
    flags = ("EARSHOT_OFFLINE", "HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")
    anteriores = {k: os.environ.get(k) for k in flags}
    try:
        os.environ.update(dict.fromkeys(flags, "1"))
        try:
            if a.pedido:
                from earshot.match import match
                r = match(str(a.entrada), a.pedido)
            else:
                from earshot.describe import describe
                r = describe(str(a.entrada))
        except (ImportError, RuntimeError, OSError) as erro:
            raise ValueError(f"escuta local indisponível. Nenhum download automático. {erro}") from erro
    finally:
        for k, v in anteriores.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
    print(r["summary"])
