"""Variações de combate do jogo, feitas com o earshot (sons CC0), e corte final dos quatro toques de transição.

Uso, na raiz da Forja: python "<este arquivo>" <pasta de trabalho> <pasta godot/assets/sfx>
Os toques saem de run_inicio.py, run_vitoria.py, run_derrota.py e jogo_inicio.py (rode `audio tocar` antes).
"""
import os, re, subprocess, sys

TRAB, SFX = sys.argv[1], sys.argv[2]
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
M = "aresample=44100,aformat=channel_layouts=mono"
BASE = {  # nome: (pedido, semente)
    "corte": ("a sword swung through the air", 7), "clava": ("a low heavy whoosh of a club swung through the air", 5),
    "lamina": ("a sword cutting into something soft", 4), "soco": ("a punch landing on a body, a fast heavy thwack", 3),
    "fogo": ("a burst of flame whooshing up", 2), "baque": ("a deep heavy thud with a short swell into it", 2),
    "pedra": ("a rock cracking and crumbling", 2)}
EFEITOS = {  # arquivo: (pico em dB, entradas, filtro)
    "golpe_corte_3": (-6.4, ["corte"], f"[0]{M},atrim=0:0.34,afade=t=out:st=0.24:d=0.1[o]"),
    "golpe_pesado_2": (-6.5, ["clava"], f"[0]{M},atrim=0:0.5,afade=t=out:st=0.36:d=0.14[o]"),
    "acerto_lamina_3": (-4.6, ["lamina", "soco"], f"[0]{M},atrim=0.07:0.4,asetpts=PTS-STARTPTS,afade=t=out:st=0.2:d=0.13[x];"
        f"[1]{M},volume=-6dB[y];[x][y]amix=2:duration=longest:normalize=0[o]"),
    "acerto_pesado_2": (-4.3, ["soco", "lamina", "baque"], f"[0]{M},asetrate=35280,aresample=44100[x];"
        f"[1]{M},atrim=0.07:0.5,asetpts=PTS-STARTPTS,asetrate=34400,aresample=44100,volume=-5dB,afade=t=out:st=0.3:d=0.2[y];"
        f"[2]{M},volume=-4dB,atrim=0.05:0.45,asetpts=PTS-STARTPTS[z];[x][y][z]amix=3:duration=longest:normalize=0,atrim=0:0.5,afade=t=out:st=0.35:d=0.15[o]"),
    "acerto_fogo_2": (-5.7, ["fogo", "soco"], f"[0]{M},atrim=0.75:1.4,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st=0.25:d=0.4[x];"
        f"[1]{M},volume=-9dB[y];[x][y]amix=2:duration=longest:normalize=0[o]"),
    "ogro_pancada_2": (-3.5, ["baque", "pedra", "soco"], f"[0]{M},asetrate=35280,aresample=44100[x];"
        f"[1]{M},asetrate=33000,aresample=44100,volume=-5dB,afade=t=out:st=0.6:d=0.5[y];[2]{M},asetrate=30900,aresample=44100,volume=-2dB[z];"
        "[x][y][z]amix=3:duration=longest:normalize=0,atrim=0:1.1,afade=t=out:st=0.8:d=0.3[o]")}
TOQUES = {"run_inicio": (3.0, 0.9), "run_vitoria": (6.3, 1.4), "run_derrota": (7.6, 1.8), "jogo_inicio": (3.4, 0.8)}


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


os.makedirs(TRAB, exist_ok=True)
for nome, (pedido, semente) in BASE.items():
    if not os.path.exists(f"{TRAB}/{nome}.wav"):
        subprocess.run(f'npm run -s forge -- audio criar "{pedido}" "{TRAB}/{nome}.wav" --semente {semente}', shell=True, check=True, stdout=subprocess.DEVNULL)
for nome, (pico, entradas, filtro) in EFEITOS.items():
    ff(*sum((["-i", f"{TRAB}/{e}.wav"] for e in entradas), []), "-filter_complex", filtro, "-map", "[o]", "-ac", "1", "-c:a", "pcm_f32le", f"{TRAB}/_m.wav")
    t = subprocess.run(["ffmpeg", "-hide_banner", "-i", f"{TRAB}/_m.wav", "-af", "astats=measure_perchannel=none", "-f", "null", "-"], capture_output=True, text=True).stderr
    atual = float(re.search(r"Peak level dB: ([-\d.]+)", t)[1])
    ff("-i", f"{TRAB}/_m.wav", "-af", f"volume={pico - atual}dB", "-c:a", "libvorbis", "-q:a", "6", f"{SFX}/{nome}.ogg")
for nome, (dura, saida) in TOQUES.items():
    ff("-i", f"{ASSETS}/{nome}/{nome}.ogg", "-t", str(dura), "-af", f"afade=t=out:st={dura - saida}:d={saida}:curve=qsin", "-c:a", "libvorbis", "-q:a", "6", f"{SFX}/{nome}.ogg")
