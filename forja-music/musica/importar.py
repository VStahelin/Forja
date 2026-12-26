"""Transforma as gravações originais da Versilian (CC0) no banco enxuto da Forja.

Apara o silêncio, limita a duração, iguala o volume, mede a afinação real de cada gravação e grava FLAC.
Uso: python -m musica importar <clone VCSL> <clone VSCO-2-CE> <pasta de saída> [instrumento ...]
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, resample_poly

from .instrumentos import TAXA
from .partitura import nota

SOPRO, HARPA = "Aerophones/Edge-blown Aerophones/", "Chordophones/Composite Chordophones/"
TAMBOR, METAL = "Membranophones/Struck Membranophones/", "Idiophones/Struck Idiophones/"
CITARA = "Chordophones/Zithers/"
VARIOS = "VSCO 1 Percussion/"
V, S = "vcsl", "vsco"
# nome: (tipo, estéreo, soltura em s, segundos máximos, {articulação: (biblioteca, pasta, filtro)})
MAPA = {
    "flauta_doce_soprano": ("sustentado", False, .09, 5, {"sustenta": (V, SOPRO + "Baroque Soprano Recorder/Sustain", ""), "curta": (V, SOPRO + "Baroque Soprano Recorder/Staccato", "")}),
    "flauta_doce_contralto": ("sustentado", False, .10, 5, {"sustenta": (V, SOPRO + "Baroque Alto Recorder/SusVib", ""), "curta": (V, SOPRO + "Baroque Alto Recorder/Staccato", "")}),
    "flauta_doce_tenor": ("sustentado", False, .11, 5, {"sustenta": (V, SOPRO + "Baroque Tenor Recorder/SusVib", ""), "curta": (V, SOPRO + "Baroque Tenor Recorder/Staccato", "")}),
    "flauta_doce_baixo": ("sustentado", False, .12, 5, {"sustenta": (V, SOPRO + "Baroque Bass Recorder/SusVib", ""), "curta": (V, SOPRO + "Baroque Bass Recorder/Staccato", "")}),
    "orgao_renascenca": ("sustentado", True, .25, 5, {"sustenta": (V, SOPRO + "Renaissance Organ/8'", "")}),
    "harpa": ("pincado", False, .6, 5, {"normal": (V, HARPA + "Folk Harp", "")}),
    "cordas_dedilhadas": ("pincado", False, .18, 4, {"normal": (V, HARPA + "Strumstick/Finger", "")}),
    "salterio": ("pincado", False, .5, 4, {"normal": (V, CITARA + "Psaltery, Bowed and Plucked/Pluck", "")}),
    "salterio_arco": ("sustentado", False, .25, 5, {"sustenta": (V, CITARA + "Psaltery, Bowed and Plucked/LongBow", ""), "curta": (V, CITARA + "Psaltery, Bowed and Plucked/Spiccato", "")}),
    "cravo": ("pincado", False, .15, 5, {"normal": (V, CITARA + "Harpsichord, Italian/Sustains/stop1", "")}),
    "sinos": ("pincado", False, 2.0, 6, {"normal": (V, METAL + "Tubular Bells 1", "")}),
    "violinos": ("sustentado", True, .25, 5, {"sustenta": (S, "Strings/Violin Section/susVib", ""), "curta": (S, "Strings/Violin Section/Spic", "")}),
    "violas": ("sustentado", True, .25, 5, {"sustenta": (S, "Strings/Viola Section/susvib", ""), "curta": (S, "Strings/Viola Section/spic", "")}),
    "violoncelos": ("sustentado", True, .28, 5, {"sustenta": (S, "Strings/Cello Section/susvib", ""), "curta": (S, "Strings/Cello Section/spic", "")}),
    "contrabaixo": ("sustentado", False, .25, 5, {"sustenta": (S, "Strings/Solo Contrabass/SusVib", ""), "curta": (S, "Strings/Solo Contrabass/Spic", ""), "pizz": (S, "Strings/Solo Contrabass/Pizz", "")}),
    "violino_solo": ("sustentado", False, .15, 5, {"sustenta": (S, "Strings/Solo Violin/Arco Vib", "")}),
    "trompa": ("sustentado", False, .2, 5, {"sustenta": (S, "Brass/F Horn/sus", ""), "curta": (S, "Brass/F Horn/stac", "")}),
    "trombone": ("sustentado", False, .2, 5, {"sustenta": (S, "Brass/Tenor Trombone/sus", "")}),
    "adufe": ("percussao", False, .3, 3, {"grave": (V, TAMBOR + "Frame Drum", "HDrumL_Hit_"), "agudo": (V, TAMBOR + "Frame Drum", "HDrumS_Hit_"), "abafado": (V, TAMBOR + "Frame Drum", "HDrumS_HitMuted"), "mao": (V, TAMBOR + "Frame Drum", "HDrumL_Hand")}),
    "darbuca": ("percussao", False, .2, 1.5, {f"g{i}": (V, TAMBOR + "Darbuka", f"Darbuka_{i}_") for i in (1, 2, 3, 4)}),
    "bumbo": ("percussao", True, .5, 4, {"normal": (V, TAMBOR + "Bass Drum 1", "")}),
    "caixa_de_corda": ("percussao", False, .3, 2, {"grave": (V, TAMBOR + "Snare Drum, Rope Tension/Low", "_ns_"), "esteira": (V, TAMBOR + "Snare Drum, Rope Tension/Hi", "_sn_")}),
    "pandeiro": ("percussao", False, .3, 1.5, {"normal": (V, METAL + "Tambourine 1", "Hit"), "chacoalho": (V, METAL + "Tambourine 1", "Shake")}),
    "timpanos": ("percussao", True, .6, 4, {f"t{i}": (S, "Percussion/Timpani", f"Timpani{i}_Hit") for i in (1, 2, 3, 4, 5)}),
    "charamela": ("sustentado", False, .1, 5, {"sustenta": (S, "Woodwinds/Oboe/Sus", ""), "curta": (S, "Woodwinds/Oboe/Stacc", "")}),
    "fagote": ("sustentado", False, .12, 5, {"sustenta": (S, "Woodwinds/Bassoon/sus", ""), "curta": (S, "Woodwinds/Bassoon/stac", "")}),
    "trompete": ("sustentado", False, .15, 5, {"sustenta": (S, "Brass/Trumpet/sus", ""), "curta": (S, "Brass/Trumpet/stac", "")}),
    "trombone_marcado": ("sustentado", False, .15, 5, {"curta": (S, "Brass/Tenor Trombone/stac", "")}),
    "tuba": ("sustentado", False, .2, 5, {"sustenta": (S, "Brass/Tuba/sus", ""), "curta": (S, "Brass/Tuba/stac", "")}),
    "orgao_tubos": ("sustentado", True, .4, 5, {"sustenta": (V, SOPRO + "Pipe Organ/Loud", ""), "suave": (V, SOPRO + "Pipe Organ/Quiet", "")}),
    "orgao_pedal": ("sustentado", True, .5, 5, {"sustenta": (V, SOPRO + "Pipe Organ/Loud Pedal", "")}),
    "violinos_tremolo": ("sustentado", True, .3, 5, {"sustenta": (S, "Strings/Violin Section/Trem", "")}),
    "violas_tremolo": ("sustentado", True, .3, 5, {"sustenta": (S, "Strings/Viola Section/trem", "")}),
    "violinos_pizz": ("pincado", True, .3, 2, {"normal": (S, "Strings/Violin Section/Pizz", "")}),
    "bigorna": ("percussao", False, .4, 2.5, {f"g{i}": (V, METAL + "Anvil", f"Anvil_Hit{i}_") for i in (1, 2, 3)}),
    "ferro": ("percussao", False, .3, 2, {"martelo": (V, METAL + "Brake Drum", "BrakeDrum1_Hammer"), "solto": (V, METAL + "Brake Drum", "BrakeDrum1_Susp")}),
    "tronco": ("percussao", False, .2, 1.5, {"agudo": (V, METAL + "Slit Drum", "LogDrumHi"), "grave": (V, METAL + "Slit Drum", "LogDrumLo")}),
    "tamanco": ("percussao", False, .15, 1, {"seco": (S, VARIOS + "varWood", "wood_click"), "claro": (S, VARIOS + "varWood", "claves_")}),
    "catraca": ("percussao", False, .2, 2, {"normal": (V, METAL + "Ratchet", "Ratchet1_Crank"), "rapida": (V, METAL + "Ratchet", "Ratchet1_Fast")}),
    "chicote": ("percussao", False, .2, 1.2, {"normal": (V, METAL + "Slapstick", "slapstick_rr")}),
    "corrente": ("percussao", False, .3, 1.5, {"normal": (S, VARIOS + "varMetal/various", "sleighbell2_hit"), "sacode": (S, VARIOS + "varMetal/various", "sleighbell2_shake")}),
    "tambor_gigante": ("percussao", True, .6, 4, {"macete": (S, VARIOS + "drums/other/ethnic/giant/mallet", ""), "baqueta": (S, VARIOS + "drums/other/ethnic/giant/sticks", ""), "mao": (S, VARIOS + "drums/other/ethnic/giant/hand", "hit")}),
    "tons": ("percussao", False, .4, 2.5, {"agudo": (V, TAMBOR + "Tom 1/Mallet", ""), "grave": (V, TAMBOR + "Tom 2/Mallet", "")}),
    "gongo": ("percussao", True, 1.5, 8, {"normal": (S, VARIOS + "varMetal/Gong", "gong_hit")}),
}
FORCAS = {"ppp": 1, "pp": 2, "p": 3, "mp": 4, "mf": 5, "f": 6, "ff": 7, "fff": 8}


def mede_midi(x: np.ndarray, taxa: int, chute: float) -> tuple[float, float]:
    """Afinação real, em MIDI, perto de chute + oitavas. Devolve também a clareza (0 a 1)."""
    ini = int(.12 * taxa)
    q = x[ini:ini + int(.7 * taxa)].astype(float)
    if len(q) < .15 * taxa:
        q = x[int(.03 * taxa):].astype(float)
    q = q - q.mean()
    ac = fftconvolve(q, q[::-1])[len(q) - 1:]
    n = np.arange(len(q), 0, -1)
    ac = (ac / n) / (ac[0] / n[0] + 1e-12)
    melhor = (0.0, chute)
    for oit in (-24, -12, 0, 12, 24):
        f = 440 * 2 ** ((chute + oit - 69) / 12)
        a, b = int(taxa / f / 2 ** (.7 / 12)), int(taxa / f * 2 ** (.7 / 12)) + 2
        if a < 8 or b >= len(q) // 2:
            continue
        i = a + int(np.argmax(ac[a:b]))
        e, m, d = ac[i - 1], ac[i], ac[i + 1]
        p = i + (.5 * (e - d) / (e - 2 * m + d) if abs(e - 2 * m + d) > 1e-12 else 0)
        # O período real tem pico alto; os múltiplos dele também. Prefira o mais agudo entre quase iguais.
        if m > melhor[0] * 1.03:
            melhor = (float(m), 69 + 12 * np.log2(taxa / p / 440))
        elif m > melhor[0] * .97:
            melhor = (float(m), max(melhor[1], 69 + 12 * np.log2(taxa / p / 440)))
    return melhor[1], melhor[0]


def _forca(nome: str) -> int:
    m = re.search(r"_v[l]?(\d)", nome, re.I)
    if m:
        return int(m[1])
    m = re.search(r"_(ppp|pp|p|mp|mf|fff|ff|f)(?:_|$)", nome)
    return FORCAS[m[1]] if m else 1


def _prepara(caminho: Path, estereo: bool, maximo: float, percussao: bool):
    x, taxa = sf.read(caminho, dtype="float64", always_2d=True)
    if taxa != TAXA:
        x = resample_poly(x, TAXA, taxa, axis=0) if taxa % 100 else resample_poly(x, TAXA // 300, taxa // 300, axis=0)
    x = x if estereo else x.mean(axis=1, keepdims=True)
    env = np.abs(x).max(axis=1)
    ini = max(0, int(np.argmax(env > env.max() * (.05 if percussao else .04))) - int(.004 * TAXA))
    x = x[ini:ini + int(maximo * TAXA)]
    env = np.abs(x).max(axis=1)
    fim = len(env) - int(np.argmax(env[::-1] > env.max() * .0015))
    x = x[:max(fim, int(.1 * TAXA))]
    n = int(.003 * TAXA)
    x[:n] *= np.linspace(0, 1, n)[:, None]
    n = min(len(x) // 3, int(.25 * TAXA))
    x[-n:] *= np.linspace(1, 0, n)[:, None] ** 2
    # Nível pelo trecho de 0,4 s mais forte, para notas vizinhas soarem do mesmo tamanho.
    j = min(len(x), int((.08 if percussao else .4) * TAXA))
    rms = np.sqrt(fftconvolve((x ** 2).mean(axis=1), np.ones(j) / j, mode="valid").max())
    return x * min(.1 / rms, .97 / np.abs(x).max())


def importar(vcsl: Path, vsco: Path, saida: Path, so: list[str] = ()) -> list[str]:
    raizes, avisos = {V: Path(vcsl), S: Path(vsco)}, []
    for nome, (tipo, estereo, soltura, maximo, arts) in MAPA.items():
        if so and nome not in so:
            continue
        pasta = Path(saida) / nome
        pasta.mkdir(parents=True, exist_ok=True)
        for velho in pasta.glob("*.flac"):
            velho.unlink()
        articulacoes, origens = {}, []
        for art, (bib, sub, filtro) in arts.items():
            arquivos = sorted(p for p in (raizes[bib] / sub).glob("*.wav") if filtro in p.name)
            if not arquivos:
                raise SystemExit(f"{nome}/{art}: nada em {raizes[bib] / sub} com {filtro!r}")
            origens.append(f"{'VCSL' if bib == V else 'VSCO-2-CE'}/{sub}")
            grupos: dict = {}
            for p in arquivos:
                m = re.search(r"_([A-G](?:#|b)?)(-?\d)(?=_|$)", p.stem)
                if tipo != "percussao" and not m:
                    raise SystemExit(f"Sem nota no nome: {p}")
                grupos.setdefault(nota(m[1] + m[2]) if tipo != "percussao" else None, {}).setdefault(_forca(p.stem), []).append(p)
            lista = []
            for midi, camadas in sorted(grupos.items(), key=lambda g: g[0] or 0):
                niveis = sorted(camadas)
                # Percussão guarda até 4 forças. Instrumento com nota guarda a mais fraca e a mais forte.
                if tipo == "percussao":
                    niveis = [niveis[i] for i in sorted({round(k * (len(niveis) - 1) / 3) for k in range(4)})]
                elif len(niveis) > 1:
                    niveis = [niveis[0], niveis[-1]]
                for k, nv in enumerate(niveis):
                    for volta, p in enumerate(sorted(camadas[nv])[:2]):
                        x = _prepara(p, estereo, 1.2 if art == "curta" else maximo, tipo == "percussao")
                        arq = "_".join(filter(None, [art, re.search(r"_([A-G]#?-?\d)", p.stem)[1].replace("#", "s") if midi is not None else "", f"f{k + 1}", str(volta + 1)])) + ".flac"
                        sf.write(pasta / arq, x, TAXA, subtype="PCM_16")
                        a = {"arq": arq, "forca": round((k + 1) / len(niveis), 3)}
                        if midi is not None:
                            medido, clareza = mede_midi(x.mean(axis=1), TAXA, midi)
                            a.update(nominal=midi, medido=medido, clareza=clareza)
                        lista.append(a)
            if tipo != "percussao":
                # A oitava do nome varia entre bibliotecas. Vale a que a maioria das gravações mostra.
                oit = 12 * round(float(np.median([a["medido"] - a["nominal"] for a in lista])) / 12)
                for a in lista:
                    certo = a.pop("nominal") + oit
                    desvio = a.pop("medido") - certo
                    desvio -= 12 * round(desvio / 12)
                    clareza = a.pop("clareza")
                    if nome == "sinos":
                        desvio = 0  # som de sino não tem período fixo: a medida erra, a nota do nome vale
                    elif clareza < .5 or abs(desvio) > .45 and clareza < .9:
                        avisos.append(f"{nome}/{a['arq']}: afinação incerta ({desvio * 100:+.0f} cents, clareza {clareza:.2f}), usei a do nome")
                        desvio = 0
                    a["midi"] = round(certo + desvio, 3)
            articulacoes[art] = lista
        info = {"tipo": tipo, "soltura": soltura, "origem": sorted(set(origens)), "licenca": "CC0-1.0", "articulacoes": articulacoes}
        (pasta / "instrumento.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        ms = [a["midi"] for l in articulacoes.values() for a in l if "midi" in a]
        print(f"{nome}: {sum(map(len, articulacoes.values()))} gravações" + (f", MIDI {min(ms):.1f} a {max(ms):.1f}" if ms else ""))
    return avisos
