"""Peças prontas de música medieval: danças, bordão, acompanhamentos, enfeites e segunda voz.

Inspirado em danças e modos antigos, com liberdade de trilha de jogo. Não é reconstituição histórica.
"""
from __future__ import annotations

from .partitura import ErroDePartitura, Evento, Musica, Trilha, acorde

# Cada dança: compasso, faixa de bpm (em semínimas), passo do desenho e as batidas de um compasso.
DANCAS = {
    "jiga": dict(compasso="6/8", bpm=(150, 185), passo=.5, clima="festa rápida, taverna",
                 grave="X..o..", abafado="..o.xo", pandeiro="o.oX.o"),
    "saltarelo": dict(compasso="6/8", bpm=(165, 200), passo=.5, clima="salto, perseguição leve, feira",
                      grave="X..X..", abafado=".ox.ox", pandeiro="X.xX.x"),
    "tordion": dict(compasso="6/8", bpm=(120, 150), passo=.5, clima="dança de casal, alegre sem correr",
                    grave="X.....", abafado="..xx.o", pandeiro="o..x.."),
    "estampida": dict(compasso="3/4", bpm=(110, 145), passo=.5, clima="dança batida no pé, rústica",
                      grave="X.....", abafado="..x.xo", pandeiro="X.o.o."),
    "cantiga": dict(compasso="3/4", bpm=(70, 100), passo=.5, clima="balada, história contada, saudade",
                    grave="x.....", abafado="....o.", pandeiro="......"),
    "branle": dict(compasso="4/4", bpm=(95, 125), passo=.5, clima="roda de aldeia, mercado, dia comum",
                   grave="X...x...", abafado="..x...xo", pandeiro="o.x.o.x."),
    "pavana": dict(compasso="4/4", bpm=(55, 75), passo=.5, clima="corte, rei, cerimônia, igreja",
                   grave="X...x.x.", abafado="........", pandeiro="........"),
    "marcha": dict(compasso="4/4", bpm=(90, 150), passo=.25, clima="exército, estrada, batalha",
                   grave="X.....x.X...x...", abafado="....o..o....o.oo", pandeiro="................"),
}

# Caminhos de acordes que soam antigos: sem dominante moderna, girando em volta da nota principal.
PROGRESSOES = {
    "dorico": [["Dm", "C", "Dm", "Am"], ["Dm", "F", "C", "Dm"], ["Dm", "G", "Am", "Dm"], ["F", "C", "G", "Dm"]],
    "menor": [["Dm", "C", "Bb", "Am"], ["Dm", "F", "C", "Dm"], ["Bb", "C", "Dm", "Dm"], ["Gm", "Dm", "C", "Dm"]],
    "mixolidio": [["D", "C", "G", "D"], ["D", "Am", "C", "D"], ["G", "D", "C", "D"]],
    "frigio": [["Dm", "Eb", "Cm", "Dm"], ["Dm", "Gm", "Eb", "Dm"]],
}

# Pontos de partida por cena. São sugestões: a partitura pode trocar tudo.
CLIMAS = {
    "vila-noite": dict(danca="cantiga", modo="dorico", sala="aberto", instrumentos="harpa, flauta_doce_tenor, violas, sinos"),
    "taverna": dict(danca="jiga", modo="dorico", sala="taverna", instrumentos="cordas_dedilhadas, flauta_doce_soprano, violino_solo, adufe, pandeiro"),
    "mercado": dict(danca="branle", modo="mixolidio", sala="aberto", instrumentos="cravo, flauta_doce_contralto, salterio, adufe"),
    "igreja": dict(danca="pavana", modo="dorico", sala="catedral", instrumentos="orgao_renascenca, sinos, flauta_doce_baixo"),
    "castelo": dict(danca="pavana", modo="menor", sala="salao", instrumentos="cravo, violoncelos, trompa, timpanos"),
    "estrada": dict(danca="marcha", modo="menor", sala="salao", instrumentos="violoncelos, contrabaixo, adufe, darbuca, trompa"),
    "chefe": dict(danca="marcha", modo="frigio", sala="salao", instrumentos="violoncelos, trombone, timpanos, bumbo, violinos"),
    "misterio": dict(danca="cantiga", modo="frigio", sala="catedral", instrumentos="salterio_arco, violoncelos, sinos, harpa"),
}


def percussao(m: Musica, danca: str, camada: str = "festa", volume: float = -6, inicio: int = 1,
              compassos: int | None = None, pandeiro: bool = True) -> list[Trilha]:
    """Adufe e pandeiro na batida da dança."""
    if danca not in DANCAS:
        raise ErroDePartitura(f"Dança desconhecida: {danca!r}. Use {', '.join(DANCAS)}.")
    d, n = DANCAS[danca], compassos or m.compassos - inicio + 1
    if d["compasso"] != m.compasso:
        raise ErroDePartitura(f"{danca} é em {d['compasso']}, e a música está em {m.compasso}")
    adufe = m.trilha("adufe", "adufe", camada=camada, volume=volume, pan=.1, sala=.22)
    adufe.bate(inicio, "grave", d["grave"], d["passo"], vezes=n).bate(inicio, "abafado", d["abafado"], d["passo"], vezes=n)
    trilhas = [adufe]
    if pandeiro and d["pandeiro"].strip("."):
        trilhas.append(m.trilha("pandeiro", "pandeiro", camada=camada, volume=volume - 8, pan=-.4, sala=.25, graves=500)
                       .bate(inicio, "normal", d["pandeiro"], d["passo"], vezes=n))
    return trilhas


def bordao(trilha: Trilha, notas: str = "d3 a3", inicio: int = 1, compassos: int | None = None, cada: int = 2,
           forca: float = .5) -> Trilha:
    """Nota grave presa por baixo de tudo, como na gaita de foles e na viela de roda."""
    m = trilha.musica
    fim = inicio + (compassos or m.compassos - inicio + 1)
    for c in range(inicio, fim, cada):
        trilha.toca(c, f"[{notas}]:{min(cada, fim - c) * m.batidas:g}~", forca)
    return trilha


def _na_faixa(n: int, faixa: tuple[int, int]) -> int:
    while n < faixa[0]:
        n += 12
    while n > faixa[1]:
        n -= 12
    return n


def acompanhar(trilha: Trilha, harmonia: list[str], estilo: str = "harpa", inicio: int = 1,
               faixa: tuple[int, int] = (50, 61), forca: float = .65) -> Trilha:
    """Um acorde por compasso. faixa é onde pode cair a nota mais grave (MIDI).

    harpa: sobe e desce arpejado. dedilhado: baixo e dedos alternados. rasgueado: baixo e mão cheia.
    organum: só fundamental e quinta, presas, som de canto antigo.
    """
    b = trilha.musica.batidas
    for i, nome in enumerate(harmonia):
        a = acorde(nome, 3)
        r = _na_faixa(a[0], faixa)
        t, q = r + a[1] - a[0], r + a[-1] - a[0]
        c = inicio + i
        if estilo == "organum":
            trilha.soa(c, [r, q, r + 12], b, forca)
        elif estilo in ("harpa", "dedilhado"):
            roda = [r, q, r + 12, t + 12, q + 12, t + 12, r + 12, q] if estilo == "harpa" else [r, q, t + 12, q, r + 12, q, t + 12, q]
            for k in range(int(b * 2)):
                trilha.soa(c, [roda[k % 8]], (b - k * .5) if estilo == "harpa" else .9, forca * (1 if k == 0 else .72 if k % 2 == 0 else .6), tempo=k * .5)
        elif estilo == "rasgueado":
            trilha.soa(c, [r], b * .5, forca * 1.15)
            for k in ([1, 2.5] if b == 3 else [1, 3] if b == 4 else [b / 2]):
                trilha.soa(c, [q, r + 12, t + 12], .6, forca * .8, tempo=k, arrasto=.03)
        else:
            raise ErroDePartitura(f"Estilo desconhecido: {estilo!r}. Use harpa, dedilhado, rasgueado ou organum.")
    return trilha


def graus(m: Musica, midi: int, passos: int) -> int:
    """Anda na escala da música: graus(m, d5, -2) é a terça abaixo."""
    n, direcao = midi, 1 if passos > 0 else -1
    while passos:
        n += direcao
        if n % 12 in m.escala:
            passos -= direcao
    return n


def segunda_voz(origem: Trilha, destino: Trilha, passos: int = -2, inicio: int = 1, compassos: int | None = None,
                forca: float = .85) -> Trilha:
    """Copia a melodia alguns graus acima ou abaixo. -2 é terça, -3 é quarta (mais antiga), -4 é quinta."""
    m = origem.musica
    a = (inicio - 1) * m.batidas
    b = a + (compassos or m.compassos) * m.batidas
    for e in origem.eventos:
        if e.midi is not None and a <= e.inicio < b:
            destino.eventos.append(Evento(e.inicio, e.duracao, graus(m, e.midi, passos), e.forca * forca, ligada=e.ligada))
    return destino


def enfeitar(trilha: Trilha, quanto: float = .4, minimo: float = 1.0) -> Trilha:
    """Põe notinhas de passagem antes das notas longas, como faz quem toca flauta e rabeca."""
    import random
    m, novos = trilha.musica, []
    sorte = random.Random(f"{m.semente}-{trilha.nome}")
    for e in trilha.eventos:
        if e.midi is None or e.duracao < minimo or sorte.random() > quanto:
            novos.append(e)
            continue
        g, cima = .07 * m.bpm / 60, graus(m, e.midi, 1)
        if sorte.random() < .5:  # apojatura: encosta por cima
            novos += [Evento(e.inicio, g, cima, e.forca * .8, ligada=True),
                      Evento(e.inicio + g, e.duracao - g, e.midi, e.forca, ligada=e.ligada)]
        else:  # mordente: nota, vizinha, nota
            novos += [Evento(e.inicio, g, e.midi, e.forca, ligada=True), Evento(e.inicio + g, g, cima, e.forca * .75, ligada=True),
                      Evento(e.inicio + 2 * g, e.duracao - 2 * g, e.midi, e.forca, ligada=e.ligada)]
    trilha.eventos[:] = novos
    return trilha
