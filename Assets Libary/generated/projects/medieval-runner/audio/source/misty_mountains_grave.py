"""Transcrição auditiva e espectral do MP3 fornecido. Tempos absolutos em segundos.
60 bpm serve apenas como régua de segundos. O canto tem andamento livre.
Cada linha termina em pausa. O coro está reduzido às linhas mais audíveis.
"""
from musica import Musica
from musica.partitura import nota

m=Musica("Misty Mountains | Grave contínuo",60,24,tom="g dorico",sala="catedral",loop=False,volume_lufs=-18,tags="cover, teste, acústico, instrumental, Misty Mountains")
mel=m.trilha("Canto","violoncelos","arco",pan=-.10,sala=.74,agudos=880,humano=0)
har=m.trilha("Sopro","trompa","sopro",pan=.11,sala=.84,volume=-4,agudos=620,humano=0)
low=m.trilha("Coro grave","contrabaixo","grave",pan=.02,sala=.61,volume=-5,agudos=410,humano=0)

def frase(forca,linha):
    pontos=linha.split()
    for i in range(0,len(pontos)-2,2):
        t,n,fim=float(pontos[i]),nota(pontos[i+1]),float(pontos[i+2])
        vel=forca*(.87 if fim-t<.5 else 1)
        for tr in [mel,har]:
            tr.soa(1,[n],fim-t+.105,vel,tempo=t-.105)

# Vocalização
frase(.40,"0.90 g2 2.90")
frase(.53,"3.05 f2 4.22 g2 5.85 bb2 6.55 c3 7.00 d3 7.39 c3 7.87 bb2 8.42 a2 8.96 g2 11.23")
frase(.48,"11.62 d2 12.29 g2 12.89 a2 16.01 bb2 16.78 c3 17.22 bb2 17.51 a2 18.02 g2 20.20")
# Primeira estrofe
frase(.66,"21.23 d2 21.78 f2 22.42 g2 23.57")
frase(.68,"24.17 bb2 24.75 c3 25.23 d3 25.56 c3 25.89 bb2 26.46 a2 26.93")
frase(.60,"27.11 g2 28.76")
frase(.65,"30.06 d2 30.73 f2 30.98 g2 31.29 a2 31.81 a2 34.19")
frase(.62,"34.55 bb2 35.22 c3 35.73 bb2 36.01 a2 36.37 g2 38.33")
frase(.72,"39.27 bb2 39.86 c3 40.78 a2 41.20 d3 43.61")
frase(.65,"43.98 bb2 44.39 c3 45.24 a2 45.63 c3 46.15 a2 48.16")
frase(.66,"48.99 f2 49.54 a2 50.13 bb2 50.66 bb2 52.68")
frase(.60,"53.01 bb2 53.73 a2 54.20 bb2 54.81 g2 57.04")
# Segunda estrofe, vozes sobrepostas
frase(.75,"57.69 d2 58.25 d2 58.81 f2 59.47 g2 60.79")
frase(.71,"61.50 bb2 62.14 c3 62.81 a2 63.12 c3 63.50 d3 63.72 c3 64.12 g2 66.22")
frase(.72,"66.72 d2 67.26 g2 67.93 a2 68.42 a2 69.03 f2 70.52")
frase(.67,"70.88 g2 71.82 a2 72.28 g2 72.98 e2 75.47")
frase(.77,"75.81 bb2 76.23 c3 76.94 a2 77.49 d3 79.75")
frase(.73,"80.33 bb2 81.14 c3 81.70 a2 82.09 e2 82.97 c3 84.73")
frase(.70,"85.47 d3 86.13 e3 86.79 bb2 87.55 bb2 88.34 bb2 89.11 bb2 90.18 g2 92.78")

for inicio,fim,n in [
    (1.52,3.74,"d2"),(12.42,15.87,"d2"),(22.51,24.05,"d2"),(24.87,26.78,"f2"),
    (32.46,34.35,"d2"),(41.50,43.75,"f2"),(46.31,48.58,"e2"),(50.23,54.69,"f2"),
    (59.53,61.27,"d2"),(61.60,63.90,"f2"),(64.17,66.37,"d2"),(68.65,69.00,"d2"),
    (77.59,82.04,"f2"),(83.03,84.87,"e2"),(86.88,90.13,"f2"),(90.33,92.57,"d2")]:
    low.soa(1,[nota(n)],fim-inicio,.47,tempo=inicio)



# Ligaduras e fusão de ataques repetidos na mesma altura.
for tr in (mel,har,low):
    unidos=[]
    for ev in tr.eventos:
        if unidos and unidos[-1].midi==ev.midi and ev.inicio-unidos[-1].inicio-unidos[-1].duracao<.18:
            unidos[-1].duracao=ev.inicio+ev.duracao-unidos[-1].inicio
        else:
            unidos.append(ev)
    tr.eventos=unidos
    for ev in unidos:
        ev.ligada=True
