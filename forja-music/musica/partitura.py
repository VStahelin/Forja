"""Partitura em código: trilhas, notas e batidas. Não gera som, só guarda o que tocar e quando."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

SEMITONS = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
ESCALAS = {
    "maior": [0, 2, 4, 5, 7, 9, 11],
    "menor": [0, 2, 3, 5, 7, 8, 10],
    "dorico": [0, 2, 3, 5, 7, 9, 10],
    "frigio": [0, 1, 3, 5, 7, 8, 10],
    "mixolidio": [0, 2, 4, 5, 7, 9, 10],
    "menor-harmonica": [0, 2, 3, 5, 7, 8, 11],
}
ACORDES = {"": [0, 4, 7], "m": [0, 3, 7], "5": [0, 7], "7": [0, 4, 7, 10], "m7": [0, 3, 7, 10],
           "sus2": [0, 2, 7], "sus4": [0, 5, 7], "dim": [0, 3, 6]}
NOTA = re.compile(r"([a-g])(#|b)?(-?\d)$")
PEDACO = re.compile(r"(\[[^\]]+\]|[^\s:\[\]]+?)(?::(\d*\.?\d+))?([!?~]*)$")


class ErroDePartitura(ValueError):
    pass


def nota(nome: str) -> int:
    """'d4' vira o número MIDI 62. O dó central é c4."""
    m = NOTA.match(nome.lower())
    if not m:
        raise ErroDePartitura(f"Nota inválida: {nome!r}. Use letra, # ou b e oitava, como d4 ou f#5.")
    letra, acidente, oitava = m.groups()
    return SEMITONS[letra] + {"#": 1, "b": -1, None: 0}[acidente] + 12 * (int(oitava) + 1)


def acorde(nome: str, oitava: int = 3) -> list[int]:
    """'Dm' na oitava 3 vira [50, 53, 57]."""
    m = re.match(r"([A-G])(#|b)?(.*)$", nome)
    if not m or m[3] not in ACORDES:
        raise ErroDePartitura(f"Acorde inválido: {nome!r}. Tipos: {', '.join(k or 'maior' for k in ACORDES)}.")
    base = nota(f"{m[1].lower()}{m[2] or ''}{oitava}")
    return [base + i for i in ACORDES[m[3]]]


@dataclass
class Evento:
    inicio: float  # em semínimas, desde o começo da música
    duracao: float
    midi: int | None  # None na percussão
    forca: float
    golpe: str | None = None
    ligada: bool = False


@dataclass
class Trilha:
    musica: "Musica"
    nome: str
    instrumento: str
    camada: str
    volume: float
    pan: float
    sala: float
    articulacao: str | None
    agudos: float | None
    graves: float | None
    humano: float
    eventos: list[Evento] = field(default_factory=list)
    curva: list[tuple[float, float]] = field(default_factory=list)  # (segundo, dB), somado ao volume

    def em(self, segundo: float, texto: str, forca: float = 0.7, passo: float = 1, tom: int = 0) -> "Trilha":
        """Toca a partir de um segundo exato, para casar com a imagem. Sem barras de compasso.

        passo multiplica todas as durações, e tom sobe ou desce em semitons: o mesmo tema anda mais devagar ou mais grave.
        """
        batida = self.musica.bpm / 60
        t, dur = segundo * batida, 1.0
        for p in re.findall(r"\[[^\]]+\]\S*|\S+", texto):
            m = PEDACO.match(p)
            if not m:
                raise ErroDePartitura(f"{self.nome}: não entendi {p!r}")
            corpo, d, marcas = m.groups()
            dur = float(d) if d else dur
            if dur <= 0:
                raise ErroDePartitura(f"{self.nome}: duração zero em {p!r}")
            if corpo.lower() != "r":
                f = min(1.0, max(0.05, forca + 0.2 * marcas.count("!") - 0.25 * marcas.count("?")))
                for n in corpo.strip("[]").split():
                    self.eventos.append(Evento(t, dur * passo, nota(n) + tom, f, ligada="~" in marcas))
            t += dur * passo
        return self

    def golpe(self, segundo: float, golpe: str, forca: float = 0.8) -> "Trilha":
        """Uma batida de percussão num segundo exato."""
        self.eventos.append(Evento(segundo * self.musica.bpm / 60, 1, None, forca, golpe=golpe))
        return self

    def dinamica(self, *pontos: tuple[float, float]) -> "Trilha":
        """Volume que muda durante a música: pares (segundo, dB). Entre dois pontos, sobe ou desce em linha reta.

        Dois pontos quase no mesmo segundo fazem um corte seco. Serve para crescer, sumir e calar de repente.
        """
        if any(b[0] < a[0] for a, b in zip(pontos, pontos[1:])):
            raise ErroDePartitura(f"{self.nome}: os segundos da dinâmica precisam vir em ordem")
        self.curva = list(pontos)
        return self

    def toca(self, compasso: float, texto: str, forca: float = 0.7, oitava: int = 0, vezes: int = 1) -> "Trilha":
        """Escreve uma melodia a partir de um compasso (o primeiro é o 1).

        'd4:1 f4:.5 a4 r [d3 a3]:2! |'  nota:duração em semínimas, e a duração vale até mudar.
        r é pausa, [ ] é acorde, ! é acento, ? é fraca, ~ liga na nota seguinte.
        | confere se a conta do compasso fechou.
        """
        comp = self.musica.batidas
        t = (compasso - 1) * comp
        for _ in range(vezes):
            dur = 1.0
            for p in re.findall(r"\[[^\]]+\]\S*|\S+", texto.replace("|", " | ")):
                if p == "|":
                    if abs(t / comp - round(t / comp)) > 1e-6:
                        raise ErroDePartitura(f"{self.nome}: a barra | caiu no tempo {t % comp:g} do compasso "
                                              f"{int(t // comp) + 1}, que tem {comp:g} tempos. Texto: {texto[:60]!r}")
                    continue
                m = PEDACO.match(p)
                if not m:
                    raise ErroDePartitura(f"{self.nome}: não entendi {p!r}")
                corpo, d, marcas = m.groups()
                dur = float(d) if d else dur
                if dur <= 0:
                    raise ErroDePartitura(f"{self.nome}: duração zero em {p!r}")
                if corpo.lower() != "r":
                    f = min(1.0, max(0.05, forca + 0.2 * marcas.count("!") - 0.25 * marcas.count("?")))
                    for n in corpo.strip("[]").split():
                        self.eventos.append(Evento(t, dur, nota(n) + 12 * oitava, f, ligada="~" in marcas))
                t += dur
        return self

    def soa(self, compasso: float, notas: list[int], duracao: float, forca: float = 0.7, tempo: float = 0,
            arrasto: float = 0) -> "Trilha":
        """Toca uma lista de notas juntas. arrasto, em semínimas, espalha as notas como numa mão no alaúde."""
        t = (compasso - 1) * self.musica.batidas + tempo
        for i, n in enumerate(notas):
            self.eventos.append(Evento(t + i * arrasto, duracao - i * arrasto, n, forca))
        return self

    def bate(self, compasso: float, golpe: str, desenho: str, passo: float = 0.25, forca: float = 0.8,
             vezes: int = 1) -> "Trilha":
        """Percussão em desenho: X forte, x média, o fraca, . nada. Espaços e | são ignorados."""
        t = (compasso - 1) * self.musica.batidas
        for c in re.sub(r"[\s|]", "", desenho) * vezes:
            if c not in "Xxo.":
                raise ErroDePartitura(f"{self.nome}: use X, x, o ou . no desenho, e não {c!r}")
            if c != ".":
                self.eventos.append(Evento(t, passo, None, forca * {"X": 1.0, "x": 0.72, "o": 0.42}[c], golpe=golpe))
            t += passo
        return self


class Musica:
    def __init__(self, titulo: str, bpm: float, compassos: int, compasso: str = "4/4", tom: str = "d menor",
                 sala: str = "salao", loop: bool = True, volume_lufs: float = -16.0, semente: int = 1, tags: str = ""):
        cima, baixo = (int(x) for x in compasso.split("/"))
        self.titulo, self.bpm, self.compassos, self.compasso = titulo, float(bpm), int(compassos), compasso
        self.batidas = cima * 4 / baixo  # semínimas por compasso
        self.tom, self.sala, self.loop, self.volume_lufs, self.semente = tom, sala, loop, volume_lufs, semente
        self.tags = [t.strip().lower() for t in tags.split(",") if t.strip()]
        raiz, modo = tom.lower().split()
        if modo not in ESCALAS:
            raise ErroDePartitura(f"Escala desconhecida: {modo}. Use {', '.join(ESCALAS)}.")
        self.escala = {(nota(raiz + "0") + i) % 12 for i in ESCALAS[modo]}
        self.trilhas: list[Trilha] = []
        self.curva: list[tuple[float, float]] = []

    def dinamica(self, *pontos: tuple[float, float]) -> "Musica":
        """Como a dinâmica da trilha, mas na música inteira e depois do eco: é o que faz silêncio de verdade."""
        if any(b[0] < a[0] for a, b in zip(pontos, pontos[1:])):
            raise ErroDePartitura("Os segundos da dinâmica precisam vir em ordem")
        self.curva = list(pontos)
        return self

    def silencios(self, *trechos: tuple[float, float]) -> "Musica":
        """Cala tudo, até o eco, entre pares de segundos."""
        return self.dinamica(*[p for a, b in trechos for p in ((a - .12, 0), (a, -90), (b - .01, -90), (b, 0))])

    @property
    def segundos(self) -> float:
        return self.compassos * self.batidas * 60 / self.bpm

    @property
    def camadas(self) -> list[str]:
        return list(dict.fromkeys(t.camada for t in self.trilhas))

    def trilha(self, nome: str, instrumento: str, camada: str = "base", volume: float = 0, pan: float = 0,
               sala: float = 0.25, articulacao: str | None = None, agudos: float | None = None,
               graves: float | None = None, humano: float = 1.0) -> Trilha:
        """volume em dB, pan de -1 a 1, sala de 0 a 1, agudos e graves são cortes em Hz."""
        if any(t.nome == nome for t in self.trilhas):
            raise ErroDePartitura(f"Já existe uma trilha chamada {nome!r}")
        t = Trilha(self, nome, instrumento, camada, volume, pan, sala, articulacao, agudos, graves, humano)
        self.trilhas.append(t)
        return t

    def avisos(self) -> list[str]:
        """Problemas que dá para achar sem ouvir."""
        fim, saida = self.compassos * self.batidas, []
        for t in self.trilhas:
            if not t.eventos:
                saida.append(f"{t.nome}: trilha vazia")
            passou = [e for e in t.eventos if e.inicio >= fim - 1e-6 or e.inicio < 0]
            if passou:
                saida.append(f"{t.nome}: {len(passou)} notas fora dos {self.compassos} compassos")
            fora = sorted({e.midi % 12 for e in t.eventos if e.midi is not None and e.midi % 12 not in self.escala})
            if fora:
                nomes = "c c# d d# e f f# g g# a a# b".split()
                saida.append(f"{t.nome}: notas fora de {self.tom}: {', '.join(nomes[n] for n in fora)}")
        return saida
