"""Comandos da Forja Music. Na raiz da Forja: npm run forge -- audio <comando>."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import runpy
import sys
import tempfile
import time
from pathlib import Path

import soundfile as sf

from .limites import permitido

RAIZ = Path(__file__).resolve().parents[2]
BIBLIOTECA = Path(os.environ.get("ASSET_LIBRARY_ROOT") or next((p for p in (RAIZ / "Assets Library", RAIZ / "Assets Libary") if p.exists()), RAIZ / "Assets Libary"))
PROJETOS = permitido(os.environ.get("FORGE_PROJECTS_ROOT") or BIBLIOTECA / "generated" / "projects")
permitido(BIBLIOTECA)
INSTRUMENTOS = Path(os.environ.get("FORGE_INSTRUMENTOS") or RAIZ / BIBLIOTECA.name / "Sounds" / "versilian_instrumentos")
PROPRIOS = INSTRUMENTOS.parent / "forja_viela_de_roda"  # instrumentos feitos por código
HISTORICO = BIBLIOTECA / ".forja-audio.jsonl"
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,79}$")

MODELO = '''"""{titulo}: descreva onde toca e o clima."""
from musica import Musica, acorde

m = Musica("{titulo}", bpm=100, compassos=8, compasso="4/4", tom="d dorico", sala="taverna",
           tags="lugar, clima")

# Uma camada por intensidade. O jogo liga e desliga cada uma sem parar a música.
harpa = m.trilha("harpa", "harpa", camada="base", volume=-6, pan=-.2)
for i, nome in enumerate(["Dm", "C", "Dm", "Am"] * 2):
    r, t, q = acorde(nome, 3)
    harpa.soa(i + 1, [r, q, r + 12, t + 12], 3.5, arrasto=.5)

flauta = m.trilha("flauta", "flauta_doce_contralto", camada="melodia", pan=.15, sala=.35)
flauta.toca(1, "a4:1.5 g4:.5 f4:1 e4 | d4:2 e4:1 g4 | a4:1.5 c5:.5 a4:1 g4 | e4:4 |", vezes=2)
'''


class Andamento:
    """Anota o que o comando está fazendo. O painel lê para mostrar o processo ao vivo."""

    def __init__(self, a):
        alvo = getattr(a, "nome", None) or getattr(a, "saida", None)
        self.t0 = time.time()
        self.base = {"id": f"{os.getpid()}-{time.time_ns()}", "comando": a.acao, "jogo": getattr(a, "jogo", None), "alvo": Path(alvo).name if alvo else None}
        self("começando")

    def __call__(self, etapa: str, estado: str = "fazendo", detalhe: str = "") -> None:
        linha = {**self.base, "quando": round(time.time() * 1000), "segundos": round(time.time() - self.t0, 1), "etapa": etapa, "estado": estado, "detalhe": detalhe}
        try:
            with open(HISTORICO, "a", encoding="utf-8") as f:
                f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        except OSError:
            pass  # o histórico só alimenta o painel: sem ele o áudio sai igual


def _projeto(jogo: str) -> Path:
    if not ID.match(jogo):
        raise SystemExit(f"ID de projeto inválido: {jogo!r}")
    return PROJETOS / jogo / "audio"


def _receita(jogo: str, nome: str) -> Path:
    if not ID.match(nome):
        raise SystemExit(f"Nome inválido: {nome!r}. Use letras minúsculas, números, _ e -.")
    return _projeto(jogo) / "source" / f"{nome}.py"


def _abrir(receita: Path):
    if not receita.exists():
        raise SystemExit(f"Não achei {receita}. Crie com: npm run forge -- audio novo <jogo> <nome>")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    m = runpy.run_path(str(receita)).get("m")
    if m is None:
        raise SystemExit(f"{receita.name} precisa guardar a música na variável m")
    return m


def tocar(jogo: str, nome: str, wav: bool = False, andamento=lambda *a, **k: None) -> int:
    """Grava tudo numa pasta provisória e só troca os arquivos no fim. Uma queda preserva a música anterior."""
    receita = _receita(jogo, nome)
    if not receita.exists():
        _abrir(receita)
    pasta = receita.parents[1] / "assets" / nome
    pasta.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=pasta, prefix=".tocar-") as provisoria:
        return _tocar(jogo, nome, wav, andamento, pasta, Path(provisoria))


def _tocar(jogo: str, nome: str, wav: bool, andamento, destino: Path, pasta: Path) -> int:
    from . import midi
    from .conferir import conferir
    from .editar import gravar
    from .instrumentos import Banco
    from .render import renderizar
    andamento("lendo a partitura")
    receita = _receita(jogo, nome)
    t0, m = time.time(), _abrir(receita)
    marca = hashlib.sha1(receita.read_text(encoding="utf-8").encode()).hexdigest()
    andamento("tocando os instrumentos")
    r = renderizar(m, Banco(INSTRUMENTOS, PROPRIOS))
    andamento("gravando os arquivos")
    arquivos = {f"{nome}.ogg": r.mix}
    if len(r.camadas) > 1:
        arquivos |= {f"{nome}__{c}.ogg": x for c, x in r.camadas.items()}
    for arq, x in arquivos.items():
        gravar(pasta / arq, x)
    if wav:
        from .instrumentos import TAXA
        sf.write(pasta / f"{nome}.wav", r.mix, TAXA, subtype="PCM_24")
    midi.salvar(m, pasta / f"{nome}.mid")
    notas = [{"nome": t.nome, "instrumento": t.instrumento, "camada": t.camada,
              "notas": [[round(e.inicio, 3), round(e.duracao, 3), e.golpe or e.midi, round(e.forca, 2)] for e in t.eventos]} for t in m.trilhas]
    (pasta / f"{nome}.notas.json").write_text(json.dumps(notas, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    andamento("conferindo")
    laudos = [conferir(pasta / a, m.segundos if m.loop else None, m.volume_lufs if a == f"{nome}.ogg" else None, m.loop, camada="__" in a) for a in arquivos]
    ficha = {"titulo": m.titulo, "tipo": "musica", "tags": m.tags, "bpm": m.bpm, "compasso": m.compasso, "compassos": m.compassos, "tom": m.tom,
             "segundos": round(len(r.mix) / 44100, 3), "loop": m.loop, "camadas": m.camadas,
             "instrumentos": sorted({t.instrumento for t in m.trilhas}), "origem": "codigo",
             "licenca": "Composição do projeto; instrumentos Versilian CC0-1.0", "conferencia": laudos, "avisos": r.avisos,
             "partitura_sha1": marca}  # o painel compara com a partitura atual; a data muda a cada git pull
    (pasta / f"{nome}.json").write_text(json.dumps(ficha, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    prontos = {p.name for p in pasta.iterdir()}
    for p in sorted(pasta.iterdir(), key=lambda p: p.name == f"{nome}.json"):  # a ficha por último
        os.replace(p, destino / p.name)
    for velho in destino.glob(f"{nome}*.ogg"):  # camada que saiu da partitura
        if velho.name not in prontos:
            velho.unlink()
    for a in r.avisos:
        print(f"aviso  {a}")
    ruins = 0
    for l in laudos:
        ruins += bool(l["falhas"])
        print(f"{'FALHOU' if l['falhas'] else 'OK    '} {l['arquivo']} · " + " · ".join(f"{k} {v}" for k, v in l["medidas"].items()))
        for f in l["falhas"]:
            print(f"       {f}")
    print(f"{destino} ({time.time() - t0:.0f} s)")
    return 1 if ruins else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="audio", description="Forja Music: música por código e registro dos áudios de IA.")
    s = p.add_subparsers(dest="acao", required=True)
    for acao, ajuda in {"novo": "cria a partitura de uma música", "tocar": "gera OGG, camadas e MIDI, e confere"}.items():
        c = s.add_parser(acao, help=ajuda)
        c.add_argument("jogo"); c.add_argument("nome")
        if acao == "tocar":
            c.add_argument("--wav", action="store_true", help="grava também em WAV")
    c = s.add_parser("lista", help="músicas e áudios de um jogo"); c.add_argument("jogo")
    s.add_parser("instrumentos", help="instrumentos, extensão e articulações")
    c = s.add_parser("conferir", help="mede volume, pico, silêncio e emenda de qualquer OGG ou WAV")
    c.add_argument("arquivos", nargs="+", type=Path); c.add_argument("--sem-loop", action="store_true")
    c.add_argument("--camada", action="store_true", help="permite pausas longas em barramentos isolados")
    c = s.add_parser("editar", help="muda um áudio pronto e grava em outro arquivo")
    c.add_argument("entrada", type=Path); c.add_argument("saida", type=Path)
    c.add_argument("--receita", type=Path, help="JSON com as mudanças, no lugar das opções")
    c.add_argument("--cortar", nargs=2, type=float, metavar=("INICIO", "FIM"))
    for o in ("tom", "tom-fixo", "velocidade", "graves", "agudos", "corta-graves", "corta-agudos", "sujeira", "distancia", "loop", "entrada-s", "saida-s", "volume", "lufs", "pico"):
        c.add_argument(f"--{o}", type=float)
    c.add_argument("--sala", nargs=2, metavar=("NOME", "QUANTO"))
    c.add_argument("--earshot", nargs=3, action="append", metavar=("SOM", "DB", "ATRASO"),
                   help="sobrepõe um ID do catálogo, por exemplo horse/trot -6 0.2")
    c.add_argument("--misturar", nargs=3, action="append", metavar=("ARQUIVO", "DB", "ATRASO"))
    for o in ("aparar", "inverter", "mono", "forcar"):
        c.add_argument(f"--{o}", action="store_true")
    c.add_argument("--variacoes", type=int, default=0, help="quantas versões levemente diferentes")
    c = s.add_parser("criar", help="cria efeitos locais por pedido em inglês ou pesquisa o catálogo")
    c.add_argument("pedido", nargs="?")
    c.add_argument("saida", type=Path, nargs="?")
    c.add_argument("--procurar")
    c.add_argument("--variacoes", type=int, default=1)
    c.add_argument("--semente", type=int, default=0)
    c.add_argument("--forcar", action="store_true")
    c = s.add_parser("construir", help="compõe um efeito local com partes ou receita do earshot")
    c.add_argument("pedido")
    c.add_argument("saida", type=Path)
    c.add_argument("--parte", action="append")
    c.add_argument("--receita", type=Path)
    c.add_argument("--rodadas", type=int, default=0)
    c.add_argument("--semente", type=int, default=0)
    c.add_argument("--forcar", action="store_true")
    c = s.add_parser("remodelar", help="extrai um modelo de uma gravação e ressintetiza o efeito")
    c.add_argument("entrada", type=Path)
    c.add_argument("saida", type=Path)
    c.add_argument("--completo", action="store_true", help="usa o ajuste mais demorado do earshot")
    c.add_argument("--tipo", choices=["auto", "modal", "spectral", "gesture", "sines", "hybrid"], default="auto")
    c.add_argument("--ajuste", nargs=2, action="append", metavar=("CONTROLE", "VALOR"))
    c.add_argument("--semente", type=int, default=0)
    c.add_argument("--forcar", action="store_true")
    c = s.add_parser("comparar", help="mede as diferenças acústicas entre dois sons")
    c.add_argument("original", type=Path)
    c.add_argument("versao", type=Path)
    c = s.add_parser("analisar", help="descreve um som ou compara com texto usando modelos locais opcionais")
    c.add_argument("entrada", type=Path)
    c.add_argument("--pedido")
    c = s.add_parser("mesa", help="mistura vozes, efeitos, ambiente e música de uma cena, por uma receita .json")
    c.add_argument("receita", type=Path); c.add_argument("saida", type=Path); c.add_argument("--forcar", action="store_true")
    c = s.add_parser("gatilhos", help="simula a música por gatilhos de uma cutscene, por uma tabela .json do projeto")
    c.add_argument("tabela", type=Path); c.add_argument("saida", type=Path); c.add_argument("--forcar", action="store_true")
    c = s.add_parser("falar", help="fala um texto ou uma ficha .json de direção com a IA local e guarda a receita")
    c.add_argument("texto"); c.add_argument("saida", type=Path)
    c.add_argument("--personagem"); c.add_argument("--voz"); c.add_argument("--idioma"); c.add_argument("--velocidade", type=float)
    c.add_argument("--forcar", action="store_true")
    c = s.add_parser("atuar", help="gera um lote de falas em inglês com a mesma voz, pela IA local FireRedTTS3, na placa de vídeo")
    c.add_argument("lote", type=Path); c.add_argument("saida", type=Path, help="pasta dos WAV")
    c = s.add_parser("direcao", help="mostra como cada frase vai ser dita e o texto pronto para o ElevenLabs")
    c.add_argument("texto"); c.add_argument("--salvar", type=Path, help="grava a ficha .json para ajustar frase por frase")
    s.add_parser("vozes", help="personagens e vozes da IA local")
    s.add_parser("instalar-voz", help="baixa a IA de voz local (340 MB)")
    s.add_parser("bench", help="toca as músicas medievais de referência e compara com a última medição").add_argument("--aceitar", action="store_true")
    c = s.add_parser("registrar", help="guarda um áudio do Suno, ElevenLabs ou voz local com a receita")
    c.add_argument("jogo"); c.add_argument("nome"); c.add_argument("arquivo", type=Path); c.add_argument("receita", type=Path)
    c = s.add_parser("importar", help="refaz o banco de instrumentos a partir dos originais")
    c.add_argument("vcsl", type=Path); c.add_argument("vsco", type=Path); c.add_argument("instrumentos", nargs="*")
    a = p.parse_args(argv)
    if a.acao in ("lista", "instrumentos", "conferir", "vozes", "direcao"):
        return _executar(a, lambda *x, **k: None)
    andamento = Andamento(a)
    try:
        codigo = _executar(a, andamento)
    except BaseException as e:
        andamento("parou", "falhou", str(e)[:300])
        raise
    andamento("pronto" if codigo == 0 else "não passou na conferência" if a.acao in ("tocar", "bench") else "parou", "falhou" if codigo else "pronto")
    return codigo


def _executar(a, andamento) -> int:
    try:
        if a.acao == "novo":
            f = _receita(a.jogo, a.nome)
            if f.exists():
                raise SystemExit(f"Já existe {f}")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(MODELO.format(titulo=a.nome.replace("_", " ").replace("-", " ").capitalize()), encoding="utf-8")
            print(f)
        elif a.acao == "tocar":
            return tocar(a.jogo, a.nome, a.wav, andamento)
        elif a.acao == "lista":
            for f in sorted(_projeto(a.jogo).glob("assets/*/*.json")):
                if f.name != f"{f.parent.name}.json":
                    continue
                d = json.loads(f.read_text(encoding="utf-8"))
                print(f"{f.stem} · {d.get('origem')} · {d.get('segundos')} s · {d.get('licenca')}")
        elif a.acao == "instrumentos":
            from .instrumentos import Banco
            nomes = "c c# d d# e f f# g g# a a# b".split()
            banco = Banco(INSTRUMENTOS, PROPRIOS)
            for n in banco.nomes():
                i = banco[n]
                arts = ", ".join(i.info["articulacoes"])
                if i.percussao:
                    print(f"{n} · percussão · golpes: {arts}")
                else:
                    lo, hi = (round(v) for v in i.extensao())
                    print(f"{n} · {i.info['tipo']} · {nomes[lo % 12]}{lo // 12 - 1} a {nomes[hi % 12]}{hi // 12 - 1} · {arts}")
        elif a.acao == "conferir":
            from .conferir import conferir
            ruins = 0
            for f in a.arquivos:
                l = conferir(f, loop=not a.sem_loop, camada=a.camada)
                ruins += bool(l["falhas"])
                print(f"{'FALHOU' if l['falhas'] else 'OK    '} {l['arquivo']} · {l['medidas']} {'; '.join(l['falhas'])}")
            return 1 if ruins else 0
        elif a.acao == "editar":
            from .editar import OPCOES, editar
            nomes_cli = {"entrada": "entrada_s", "saida": "saida_s"}
            r = json.loads(permitido(a.receita).read_text(encoding="utf-8")) if a.receita else {}
            r = r.get("mudancas", r)
            for o in OPCOES:
                v = getattr(a, nomes_cli.get(o, o))
                if v is not None and v is not False:
                    r[o] = v
            editar(a.entrada, a.saida, r, a.variacoes, a.forcar)
        elif a.acao == "atuar":
            from .atuacao import atuar
            feitas = atuar(a.lote, a.saida)
            ruins = [i for i, f in feitas.items() if (max(t["acerto"] or 0 for t in f["tomadas"])) < .8]
            print(f"{len(feitas)} falas em {a.saida}" + (f". Confira as palavras de: {', '.join(ruins)}" if ruins else ""))
        elif a.acao == "criar":
            from .criar import criar, procurar
            if a.procurar is not None:
                if a.pedido or a.saida or not a.procurar.strip():
                    raise ValueError('use criar --procurar "termo em inglês"')
                procurar(a.procurar)
            elif a.pedido and a.saida:
                criar(a.pedido, a.saida, a.variacoes, a.semente, a.forcar)
            else:
                raise ValueError('use criar "pedido em inglês" saida.wav ou criar --procurar "termo"')
        elif a.acao == "construir":
            from .sonoplastia import construir
            construir(a)
        elif a.acao == "remodelar":
            from .sonoplastia import remodelar
            remodelar(a)
        elif a.acao == "comparar":
            from .sonoplastia import comparar
            comparar(a.original, a.versao)
        elif a.acao == "analisar":
            from .sonoplastia import analisar
            analisar(a)
        elif a.acao == "mesa":
            from .mesa import misturar
            misturar(a.receita, a.saida, a.forcar)
        elif a.acao == "gatilhos":
            from .gatilhos import simular
            if permitido(a.saida).exists() and not a.forcar:
                raise ValueError(f"já existe {a.saida}. Use --forcar para gravar por cima")
            print(f"OK     {a.saida.name} · segundos {simular(a.tabela, a.tabela.resolve().parents[1] / 'assets', a.saida):.1f}")
        elif a.acao == "falar":
            from .editar import gravar
            from .voz import falar_ia
            if permitido(a.saida).exists() and not a.forcar:
                raise ValueError(f"já existe {a.saida}. Use --forcar para gravar por cima")
            y, r = falar_ia(a.texto, a.personagem, a.voz, a.idioma, a.velocidade)
            a.saida.parent.mkdir(parents=True, exist_ok=True)
            gravar(a.saida, y)
            a.saida.with_suffix(".voz.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"{a.saida} · {len(y) / 44100:.2f} s · {r['pedido']}")
        elif a.acao == "direcao":
            from .direcao import em_palavras, ler_ficha, para_elevenlabs
            ficha = ler_ficha(a.texto)
            print("DIREÇÃO", em_palavras(ficha), "", "ELEVENLABS v4", para_elevenlabs(ficha), sep="\n")
            if a.salvar:
                if permitido(a.salvar).exists():
                    raise ValueError(f"já existe {a.salvar}")
                a.salvar.write_text(json.dumps(ficha, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        elif a.acao == "vozes":
            from .voz import PERSONAGENS, VOZES
            print("falar --personagem:", ", ".join(PERSONAGENS))
            for idioma, vs in VOZES.items():
                print(f"falar --idioma {idioma} --voz:", ", ".join(vs))
        elif a.acao == "instalar-voz":
            from .voz import instalar
            print(f"Pronto em {instalar()}")
        elif a.acao == "bench":
            from .bench import bench
            return bench(a.aceitar)
        elif a.acao == "registrar":
            from .registro import registrar
            print(registrar(_projeto(a.jogo), a.nome, a.arquivo, a.receita))
        else:
            from .importar import importar
            for aviso in importar(a.vcsl, a.vsco, INSTRUMENTOS, a.instrumentos):
                print(f"aviso  {aviso}")
    except ValueError as e:
        print(f"ERRO: {e}", file=sys.stderr)
        andamento("parou", "falhou", str(e)[:300])
        return 1
    return 0
