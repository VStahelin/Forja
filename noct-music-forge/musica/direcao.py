"""Direção de voz: como cada frase começa, termina, alonga e respira. Uma ficha serve a qualquer IA de voz."""
from __future__ import annotations

import json
import re
from pathlib import Path

FINS = ("cai", "sobe", "segura", "some", "corta", "livre")
COMECOS = ("normal", "baixo", "forte", "arrastado")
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
