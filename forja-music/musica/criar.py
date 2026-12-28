"""Efeitos locais com a cópia do earshot distribuída na Forja."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .editar import gravar, ler
from .instrumentos import TAXA
from .limites import permitido

PASTA = Path(__file__).resolve().parents[1] / "externos" / "earshot"
COMMIT = "613c86743cc912c1dbbbf7a8c54ac472184b5b05"


def _motor():
    if not (PASTA / "earshot" / "make.py").is_file():
        raise ValueError(f"cópia do earshot incompleta em {PASTA}")
    sys.path.insert(0, str(PASTA))
    try:
        import numba, soxr
        from earshot import make, __version__
        if not Path(make.__file__).resolve().is_relative_to(PASTA):
            raise ValueError("outro pacote earshot já foi carregado neste processo")
        return make, __version__
    except ImportError as erro:
        raise ValueError(f"{erro}. Rode py -3.12 -m pip install -r forja-music/requirements.txt") from erro
    finally:
        sys.path.pop(0)


def procurar(termo: str) -> None:
    motor, _ = _motor()
    print(motor.sounds(search=termo)["summary"])


def criar(pedido: str, saida: Path, variacoes=1, semente=0, forcar=False) -> list[Path]:
    if saida.suffix.lower() not in (".wav", ".ogg", ".flac"):
        raise ValueError("a saída precisa ser .wav, .ogg ou .flac")
    permitido(saida)
    motor, versao = _motor()
    # A frase também pode pedir várias tomadas. Confira todas antes de publicar a primeira.
    with TemporaryDirectory() as pasta:
        r = motor.make(pedido, str(Path(pasta) / "efeito.wav"), n=variacoes,
                       seed=semente, sr=TAXA, listen=False)
        tomadas = r["takes"]
        destinos = [saida if len(tomadas) == 1 else saida.with_stem(f"{saida.stem}_{i+1}")
                    for i in range(len(tomadas))]
        for p in destinos:
            for arquivo in (p, p.with_suffix(".criar.json")):
                if arquivo.exists() and not forcar:
                    raise ValueError(f"já existe {arquivo}. Use --forcar para gravar por cima")
        saida.parent.mkdir(parents=True, exist_ok=True)
        resumo = r["summary"]
        for p, t in zip(destinos, tomadas):
            resumo = resumo.replace(Path(t["file"]).name + ":", str(p) + ":")
        for i, (p, t) in enumerate(zip(destinos, tomadas)):
            gravar(p, ler(Path(t["file"])))
            ficha = {"pedido": pedido, "som": r["sound"], "semente": t["seed"],
                     "semente_inicial": semente, "variacoes": len(tomadas), "tomada": i+1,
                     "motor": "earshot", "versao": versao,
                     "commit": COMMIT, "licenca": "Código MIT. Fontes CC0 segundo o earshot. Ver ORIGEM.md.",
                     "arquivo": p.name, "ausentes": r["not_in_sound"], "desconhecidos": r["unknown"],
                     "alternativas": r["also"]}
            p.with_suffix(".criar.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(resumo)
        return destinos
