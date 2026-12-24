"""Direção de voz: como cada frase começa, termina, alonga e respira. Uma ficha serve a qualquer IA de voz."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

# Como a voz pode terminar: semitons em relação ao tom médio da frase.
FINS = {"cai": -8.0, "sobe": 7.0, "segura": 1.0, "some": -8.0, "corta": 0.0, "livre": None}
COMECOS = {"normal": (0.0, 0.0), "baixo": (-2.0, -7.0), "forte": (2.5, 3.0), "arrastado": (-1.0, -2.0)}  # semitons e dB
# O que cada pontuação pede quando a ficha não diz outra coisa.
PONTUACAO = {
    ".": dict(fim="cai", alonga=1.15, pausa=.45),
    ",": dict(fim="segura", alonga=1.15, pausa=.16),
    ";": dict(fim="segura", alonga=1.2, pausa=.3),
    ":": dict(fim="segura", alonga=1.1, pausa=.3),
    "?": dict(fim="sobe", alonga=1.25, pausa=.5),
    "!": dict(comeco="forte", fim="cai", alonga=1.3, pausa=.4),
    "...": dict(fim="some", alonga=1.7, pausa=.8),
    "-": dict(fim="corta", alonga=1.0, pausa=.08),
}
PERGUNTA_ABERTA = re.compile(r"^\W*(e |mas |então )?(por ?qu[eê]|quem|qual|quais|quando|quant[oa]s?|onde|aonde|como|o que|cadê)\b", re.I)
CAMPOS = {"texto", "como", "comeco", "fim", "alonga", "pausa", "ritmo", "volume", "marca"}
CAMPOS_FICHA = {"titulo", "quem", "personagem", "voz", "idioma", "frases"}


def separar(texto: str) -> list[str]:
    """Quebra o texto em frases, cada uma com a sua pontuação."""
    texto = re.sub(r"\s+", " ", texto.replace("…", "...").replace("—", "-")).strip()
    partes = re.findall(r".+?(?:\.{3}|[?!]+|[.,;:](?!\d)| -(?= )|$)(?=\s|$)", texto)
    return [p.strip() for p in partes if re.search(r"\w", p)]


def _final(texto: str) -> str:
    t = texto.rstrip(" \"'”)")
    if t.endswith("..."):
        return "..."
    if "?" in t[-3:]:
        return "?"
    return t[-1] if t[-1:] in PONTUACAO else "."


def completar(frase: dict | str) -> dict:
    """Preenche o que falta na frase a partir da pontuação e confere os valores."""
    f = {"texto": frase} if isinstance(frase, str) else dict(frase)
    if sobra := set(f) - CAMPOS:
        raise ValueError(f"campo desconhecido na direção: {', '.join(sorted(sobra))}. Use {', '.join(sorted(CAMPOS))}")
    if not str(f.get("texto", "")).strip():
        raise ValueError("toda frase da direção precisa de texto")
    ponto = _final(f["texto"])
    base = dict(comeco="normal", ritmo=1.0, volume=0.0, **{k: v for k, v in PONTUACAO[ponto].items() if k != "comeco"})
    base["comeco"] = PONTUACAO[ponto].get("comeco", "normal")
    if ponto == "?" and PERGUNTA_ABERTA.match(f["texto"]):  # "quem vem lá?" desce no fim; "você vem?" sobe
        base |= dict(comeco="forte", fim="cai")
    f = base | f
    for campo, opcoes in (("fim", FINS), ("comeco", COMECOS)):
        if f[campo] not in opcoes:
            raise ValueError(f"{campo} não pode ser {f[campo]!r}. Use {', '.join(opcoes)}")
    for campo, a, b in (("alonga", 1, 4), ("pausa", 0, 5), ("ritmo", .5, 2), ("volume", -24, 6)):
        if not a <= float(f[campo]) <= b:
            raise ValueError(f"{campo} vai de {a} a {b}, e não {f[campo]}")
    return f


def ler_ficha(origem: str) -> dict:
    """Aceita um texto solto ou o caminho de uma ficha .json."""
    if not str(origem).lower().endswith(".json"):
        return {"frases": [completar(t) for t in separar(str(origem))]}
    ficha = json.loads(Path(origem).read_text(encoding="utf-8"))
    if sobra := set(ficha) - CAMPOS_FICHA:
        raise ValueError(f"campo desconhecido na ficha: {', '.join(sorted(sobra))}. Use {', '.join(sorted(CAMPOS_FICHA))}")
    if not ficha.get("frases"):
        raise ValueError("a ficha precisa de frases")
    return ficha | {"frases": [completar(f) for f in ficha["frases"]]}


def _estica_letra(texto: str, vezes: float) -> str:
    """Repete a vogal forte da última palavra, como se escreve numa fala: 'noite' vira 'noooite'."""
    if vezes < 1.4:
        return texto
    m = list(re.finditer(r"[^\W\d_]+", texto))[-1]
    p = m[0]
    vogais = list(re.finditer(r"[aeiouáéíóúâêôãõà]+", p, re.I))
    if not vogais:
        return texto
    acento = [v for v in vogais if re.search(r"[áéíóúâêôãõ]", v[0], re.I)]
    aberta = re.search(r"[aeo](s|m|ns)?$", p, re.I)  # sem acento e terminada em a, e, o: a forte é a penúltima
    v = acento[-1] if acento else vogais[-2] if aberta and len(vogais) > 1 else vogais[-1]
    letra = v[0][0]
    i = m.start() + v.start()
    return texto[:i] + letra + letra.lower() * min(4, round((vezes - 1) * 2)) + texto[i + 1:]


def para_elevenlabs(ficha: dict) -> str:
    """O texto pronto para o modelo v4: marca de atuação, letra alongada e pontuação de cada frase."""
    linhas = []
    for f in ficha["frases"]:
        marca = f"[{f['marca']}] " if f.get("marca") else ""
        t = _estica_letra(f["texto"], f["alonga"])
        if f["fim"] == "some" and not t.endswith("..."):
            t = t.rstrip(".,!") + "..."
        if f["fim"] == "corta" and not t.endswith("-"):
            t = t.rstrip(".,!") + "—"
        linhas.append(marca + t + (" [pause]" if f["pausa"] >= .7 and f is not ficha["frases"][-1] else ""))
    return " ".join(linhas)


def em_palavras(ficha: dict) -> str:
    """A direção em português corrido, para IAs que recebem uma descrição ou para um ator."""
    fins = {"cai": "termina descendo, com certeza", "sobe": "termina subindo, esperando resposta", "segura": "fica no ar, vai continuar",
            "some": "perde o ar e some", "corta": "é cortada no meio", "livre": "termina como sair"}
    comecos = {"normal": "começa natural", "baixo": "começa baixo e contido", "forte": "ataca forte", "arrastado": "entra devagar"}
    linhas = [ficha["quem"]] if ficha.get("quem") else []
    for f in ficha["frases"]:
        extra = f", última vogal forte alongada {f['alonga']:g}x" if f["alonga"] >= 1.4 else ""
        jeito = f"{f['como']}; " if f.get("como") else ""
        linhas.append(f"“{f['texto']}”: {jeito}{comecos[f['comeco']]}, {fins[f['fim']]}{extra}, pausa de {f['pausa']:g} s.")
    return "\n".join(linhas)


def _world():
    import warnings
    with warnings.catch_warnings():  # o pyworld avisa de uma troca no setuptools que não muda nada aqui
        warnings.simplefilter("ignore")
        import pyworld
    return pyworld


def dirigir(x: np.ndarray, taxa: int, f: dict, silabas_depois: int = 1) -> np.ndarray:
    """Refaz a melodia do começo e do fim da frase e alonga a última vogal forte, mantendo o timbre."""
    pw = _world()
    from scipy.ndimage import gaussian_filter1d
    x = np.ascontiguousarray(x, dtype=np.float64)
    f0, t = pw.harvest(x, taxa, f0_floor=50, f0_ceil=500)
    f0 = pw.stonemask(x, f0, t, taxa)
    voz = np.flatnonzero(f0 > 0)
    if len(voz) < 12:
        return x
    sp, ap = pw.cheaptrick(x, f0, t, taxa), pw.d4c(x, f0, t, taxa)
    passo, meio = 1 / (t[1] - t[0]), float(np.median(np.log2(f0[voz])))
    ini, fim = voz[0], voz[-1]
    energia = gaussian_filter1d(np.log(sp[:, :int(3000 / taxa * 2 * sp.shape[1])].sum(axis=1) + 1e-12), 3)
    # A última vogal forte: o ponto de mais energia perto do fim, mais longe se ainda há sílabas fracas depois.
    a = max(ini, fim - int((.26 + .16 * silabas_depois) * passo))
    zona = [i for i in range(a, fim + 1) if f0[i] > 0]
    forte = zona[int(np.argmax(energia[zona]))]
    log = np.where(f0 > 0, np.log2(np.maximum(f0, 1)), 0)
    alvo = FINS[f["fim"]]
    if alvo is not None:
        k = np.arange(forte, fim + 1)
        rampa = (k - forte) / max(1, fim - forte)
        reta = log[forte] + (meio + alvo / 12 - log[forte]) * rampa ** .8
        peso = np.minimum(1, (k - forte + 1) / (.05 * passo))
        log[k] = np.where(f0[k] > 0, log[k] * (1 - peso) + reta * peso, 0)
    semi, ganho = COMECOS[f["comeco"]]
    n = min(len(f0), ini + int(.45 * passo))
    solta = np.ones(len(f0))
    solta[ini:n] = np.linspace(0, 1, n - ini)
    solta[:ini] = 0
    log += np.where(f0 > 0, semi / 12 * (1 - solta), 0)
    vol = 10 ** (ganho * (1 - solta) / 20)
    if f["fim"] == "some":
        vol[forte:] *= np.linspace(1, .22, len(vol) - forte)
        ap[forte:] = np.clip(ap[forte:] + np.linspace(0, .3, len(ap) - forte)[:, None], 0, 1)
    # Alonga só o miolo da vogal: as consoantes ficam do tamanho certo.
    ordem = np.arange(len(f0), dtype=float)
    if f["alonga"] > 1.01:
        m = int(.045 * passo)
        a, b = max(ini, forte - m), min(fim, forte + m)
        novo = int((b - a) + (f["alonga"] - 1) * .3 * passo)
        ordem = np.concatenate([ordem[:a], np.linspace(a, b, novo), ordem[b + 1:]])
    if f["comeco"] == "arrastado":
        b = ini + int(.3 * passo)
        ordem = np.concatenate([np.arange(b, dtype=float), ordem[ordem >= b]])
        ordem = np.concatenate([np.linspace(0, b, int(b * 1.35)), ordem[b:]])
    i = np.minimum(np.round(ordem).astype(int), len(f0) - 1)
    hz = np.where(f0[i] > 0, 2 ** log[i], 0)
    y = pw.synthesize(np.ascontiguousarray(hz), np.ascontiguousarray(sp[i] * vol[i][:, None] ** 2), np.ascontiguousarray(ap[i]), taxa)
    if f["fim"] == "corta":
        ultimo = int(np.flatnonzero(hz > 0)[-1] / passo * taxa)
        y = y[:max(1, ultimo - int(.03 * taxa))]
        n = min(len(y), int(.012 * taxa))
        y[-n:] *= np.linspace(1, 0, n)
    return y
