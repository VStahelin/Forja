"""Roda dentro do Python do FireRedTTS3, não no da Forja. Quem chama é musica/atuacao.py.

Uso: python firered.py <pasta do FireRed> <lote.json> <pasta de saída>
A pasta do FireRed tem repo/ (código oficial), pesos/ e, se houver, cache/hf com o faster-whisper.
"""
from __future__ import annotations

import difflib
import json
import os
import re
import sys
import time
from pathlib import Path


def carregar(raiz: Path):
    """O modelo Instruct em 8 GB: codificador de áudio na RAM, LLM em bf16 e atenção sdpa no lugar da flash_attn."""
    sys.path.insert(0, str(raiz / "repo"))
    import torch
    from fireredtts3.llm import fireredtts3_base as base
    from fireredtts3.redae import redae as redae_mod
    base.Qwen3_1_7B_ConfigDict["attn_implementation"] = "sdpa"
    original = redae_mod.Qwen3Config
    redae_mod.Qwen3Config = lambda *a, **k: original(*a, **{**k, "attn_implementation": "sdpa"})
    from fireredtts3.core import FireRedTTS3Instruct
    from fireredtts3.llm.fireredtts3_instruct import FireRedTTS3InstructCore
    from fireredtts3.utils.text_tokenizer import load_text_tokenizer
    pesos = raiz / "pesos"
    m = object.__new__(FireRedTTS3Instruct)
    m.device = torch.device("cuda")
    m.redae = redae_mod.RedAE.from_pretrained(str(pesos / "redae"), dtype=torch.float32, attn_implementation="sdpa").eval()
    m.redae.decoder.to(m.device)
    core = FireRedTTS3InstructCore.from_pretrained(str(pesos / "fireredtts3_instruct"), dtype=torch.float32, attn_implementation="sdpa").eval()
    for p in core.backbone_llm.parameters():
        p.data = p.data.to(torch.bfloat16)
    core.to(m.device)
    for cabeca in (core.dit_head, core.stop_head):
        cabeca.register_forward_pre_hook(lambda _m, a: (a[0].float(),))
    m.tts_core = core
    m.text_tokenizer = load_text_tokenizer(str(pesos / "text_tokenizer"))
    m._init_frontend(use_fasttext=False, use_llm_tn=False, use_wetext=False)

    def codificar(audio, sr):
        audio = m.redae.pad_to_multiple_of(audio[:1], m.redae.downsample_rate * core.patch_size)
        with torch.inference_mode():
            return m.redae.encode(audio, sr).to("cuda", torch.float32) * 0.4   # mesma escala do código oficial
    m._tokenize_audio = codificar
    return m


def ouvinte(raiz: Path):
    """Transcreve para conferir as palavras. Sem o faster-whisper, devolve None e nada é conferido."""
    try:
        from faster_whisper import WhisperModel
        w = WhisperModel("small", device="cpu", compute_type="int8")
    except Exception as e:
        print(f"sem conferência das palavras: {e}", flush=True)
        return None
    return lambda arquivo: " ".join(s.text.strip() for s in w.transcribe(str(arquivo), language="en", beam_size=5)[0])


def palavras(t: str) -> list[str]:
    return re.findall(r"[a-z']+", t.lower().replace("’", "'"))


def acerto(pedido: str, ouvido: str) -> float:
    return difflib.SequenceMatcher(None, palavras(pedido), palavras(ouvido), autojunk=False).ratio()


def main() -> None:
    raiz, lote, saida = Path(sys.argv[1]).resolve(), json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")), Path(sys.argv[3]).resolve()
    os.environ.setdefault("HF_HOME", str(raiz / "cache" / "hf"))
    os.environ["HF_HUB_OFFLINE"] = "1"
    import soundfile as sf
    import torch
    (saida / "tomadas").mkdir(parents=True, exist_ok=True)
    (saida / "vozes").mkdir(exist_ok=True)
    ouvir, m = ouvinte(raiz), carregar(raiz)
    from fireredtts3.llm.fireredtts3_instruct import FireRedTTS3Instruct as Motor

    def gravar(arquivo: Path, audio, sr: int) -> float:
        onda = audio.float().cpu().numpy()[0]
        # Fala gritada passa de 1,0 e o PCM_16 cortaria os picos: só nesse caso baixa o volume até caber.
        sf.write(arquivo, onda * min(1.0, 0.99 / max(float(abs(onda).max()), 1e-9)), sr, subtype="PCM_16")
        return audio.shape[-1] / sr

    vozes = {}
    for nome, v in lote["vozes"].items():
        arquivo = Path(v["audio"]) if v.get("audio") else saida / "vozes" / f"{nome}.wav"
        if not v.get("audio") and not arquivo.exists():
            audio, sr, plano = m.generate_voice_design(instruction=v["descricao"], text=v["texto"], language="English", seed=v.get("semente", 42))
            print(f"voz {nome}: {gravar(arquivo, audio, sr):.1f} s · {plano}", flush=True)
        ref, sr = sf.read(arquivo, dtype="float32", always_2d=True)
        vozes[nome] = (v["texto"], torch.from_numpy(ref.T[:1].copy()), sr)

    prontas = saida / "resultado.json"
    resultado = json.loads(prontas.read_text(encoding="utf-8")) if prontas.exists() else {}
    for f in lote.get("falas", []):
        if f["id"] in resultado and (saida / f"{f['id']}.wav").exists():
            continue
        texto_ref, ref, sr_ref = vozes[f["voz"]]
        tomadas = []
        for semente in f.get("sementes", lote.get("sementes", [42, 7, 123])):
            t0, arquivo = time.time(), saida / "tomadas" / f"{f['id']}_{semente}.wav"
            # O gerador do core.py quebra ao clonar (espera 3 valores e recebe 2), por isso o motor é chamado direto.
            # A transcrição e o texto novo são colados sem espaço: daí o espaço no começo.
            r = Motor.generate_tts(m, prompt_text=texto_ref, prompt_audio=ref, prompt_audio_sr=sr_ref, text=" " + f["texto"].strip(), seed=semente)
            dur = gravar(arquivo, r[0], r[1])
            ouvido = ouvir(arquivo) if ouvir else None
            tomadas.append({"semente": semente, "segundos": round(dur, 2), "ouvido": ouvido,
                            "acerto": round(acerto(f["texto"], ouvido), 2) if ouvir else None, "levou": round(time.time() - t0, 1)})
        melhor = max(tomadas, key=lambda t: t["acerto"] or 0)   # empate: fica a primeira semente
        (saida / f"{f['id']}.wav").write_bytes((saida / "tomadas" / f"{f['id']}_{melhor['semente']}.wav").read_bytes())
        resultado[f["id"]] = {"texto": f["texto"], "voz": f["voz"], "escolhida": melhor["semente"], "tomadas": tomadas}
        prontas.write_text(json.dumps(resultado, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{f['id']}: semente {melhor['semente']} · {melhor['segundos']} s · acerto {melhor['acerto']} · {melhor['ouvido']}", flush=True)


if __name__ == "__main__":
    main()
