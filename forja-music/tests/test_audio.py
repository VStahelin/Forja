"""Testes da Forja Music. Na raiz: npm run forge -- audio testar"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from musica import Musica, acorde, nota
from musica.cli import INSTRUMENTOS, main
from musica.conferir import conferir
from musica.editar import aplicar, editar, gravar
from musica.instrumentos import TAXA, Banco
from musica.medieval import DANCAS, acompanhar, graus, percussao, segunda_voz
from musica.mesa import abaixar_com, comprimir, misturar, montar
from musica.midi import salvar
from musica.partitura import ErroDePartitura
from musica.registro import registrar
from musica.render import renderizar


def tom(freq, seg=1.0, vol=.4):
    return (vol * np.sin(2 * np.pi * freq * np.arange(int(seg * TAXA)) / TAXA))[:, None]


def freq(x):
    s = x[:, 0] * np.hanning(len(x))
    f = np.abs(np.fft.rfft(s, 1 << 19))
    return float(np.argmax(f) * TAXA / (1 << 19))


class Partitura(unittest.TestCase):
    def test_notas(self):
        self.assertEqual((nota("c4"), nota("bb3"), nota("f#5")), (60, 58, 78))
        self.assertEqual(acorde("Dm", 3), [50, 53, 57])
        with self.assertRaises(ErroDePartitura):
            nota("h4")

    def test_barra_confere_a_conta(self):
        m = Musica("t", 100, 2)
        t = m.trilha("a", "harpa")
        t.toca(1, "d4:2 e4 | f4:4|")
        self.assertEqual([e.inicio for e in t.eventos], [0, 2, 4])
        with self.assertRaisesRegex(ErroDePartitura, "barra"):
            t.toca(1, "d4:3 | e4:4 |")

    def test_avisos(self):
        m = Musica("t", 100, 1, tom="d dorico")
        m.trilha("a", "harpa").toca(1, "d4 eb4 f4 g4 a4")
        self.assertIn("d#", " ".join(m.avisos()))
        self.assertIn("fora dos 1 compassos", " ".join(m.avisos()))

    def test_medieval(self):
        for d in DANCAS.values():
            cima, baixo = map(int, d["compasso"].split("/"))
            for g in ("grave", "abafado", "pandeiro"):
                self.assertAlmostEqual(len(d[g]) * d["passo"], cima * 4 / baixo)
        m = Musica("t", 160, 2, "6/8", "d dorico")
        self.assertEqual(graus(m, 74, -2), 71)
        a, b = m.trilha("a", "violino_solo"), m.trilha("b", "violino_solo")
        a.toca(1, "d5:1.5 e5")
        self.assertEqual([e.midi for e in segunda_voz(a, b, -2).eventos], [71, 72])
        with self.assertRaises(ErroDePartitura):
            percussao(m, "marcha")


class Direcao(unittest.TestCase):
    def test_pontuacao(self):
        from musica.direcao import completar, ler_ficha, para_elevenlabs, separar
        self.assertEqual(separar("Ah... Você vem? Custa 3,5 moedas, vai!"), ["Ah...", "Você vem?", "Custa 3,5 moedas,", "vai!"])
        fins = {t: completar(t)["fim"] for t in ("Você vem?", "Quem vem lá?", "Meu filho,", "Acabou.", "Nunca...")}
        self.assertEqual(list(fins.values()), ["sobe", "cai", "segura", "cai", "some"])
        self.assertEqual(para_elevenlabs({"frases": [completar({"texto": "Que noite...", "marca": "sighs", "alonga": 2})]}), "[sighs] Que noooite...")
        with self.assertRaises(ValueError):
            completar({"texto": "Vai!", "fim": "explode"})
        self.assertEqual(len(ler_ficha(str(Path(__file__).parents[1] / "docs/exemplos/rei_na_muralha.json"))["frases"]), 5)

    def test_lote_de_falas(self):
        from musica.atuacao import ler_lote
        from musica.firered import acerto
        exemplo = Path(__file__).parents[1] / "docs/exemplos/guerreiro_en.json"
        lote = ler_lote(exemplo)
        self.assertEqual(lote["falas"][0]["voz"], "bravo")
        self.assertEqual(acerto("Still standing... more or less.", "Still standing, more or less"), 1)
        self.assertLess(acerto("Out of my way!", "earn those for save"), .5)
        with tempfile.TemporaryDirectory() as d:
            for muda in ({"idioma": "pt"}, {"falas": [{"id": "a", "voz": "outra", "texto": "Hi"}]}, {"falas": [{"id": "a", "voz": "bravo", "texto": "[laughs] Hi"}]}):
                ruim = Path(d) / "ruim.json"
                ruim.write_text(json.dumps({**lote, **muda}))
                with self.assertRaises(ValueError):
                    ler_lote(ruim)


class Som(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.banco = Banco(INSTRUMENTOS)

    def musica(self):
        m = Musica("t", 120, 2, tom="d menor", sala="taverna")
        acompanhar(m.trilha("a", "harpa", camada="base"), ["Dm", "C"])
        m.trilha("b", "adufe", camada="festa").bate(1, "grave", "X...x...", .5, vezes=2)
        return m

    def test_render(self):
        r, r2 = renderizar(self.musica(), self.banco), renderizar(self.musica(), Banco(INSTRUMENTOS))
        np.testing.assert_array_equal(r.mix, r2.mix)  # mesma partitura, mesmo áudio
        self.assertEqual(len(r.mix), 4 * TAXA)
        np.testing.assert_allclose(sum(r.camadas.values()), r.mix, atol=1e-9)
        self.assertLess(abs(r.lufs + 16), .5)
        self.assertLessEqual(r.pico_db, -1)
        with tempfile.TemporaryDirectory() as d:
            gravar(Path(d) / "a.ogg", r.mix)
            self.assertEqual(conferir(Path(d) / "a.ogg", 4, -16)["falhas"], [])
            salvar(self.musica(), Path(d) / "a.mid")
            self.assertEqual((Path(d) / "a.mid").read_bytes()[:4], b"MThd")

    def test_instrumento_que_nao_existe(self):
        with self.assertRaisesRegex(ValueError, "harpa"):
            self.banco["guitarra"]

    def test_arquivos_do_banco(self):
        for n in self.banco.nomes():
            for art in self.banco[n].info["articulacoes"].values():
                for a in art:
                    self.assertTrue((self.banco[n].pasta / a["arq"]).exists(), f"{n}/{a['arq']}")


class Edicao(unittest.TestCase):
    def test_tom_e_velocidade(self):
        x = tom(440, 1.5)
        y = aplicar(x, {"tom": 12})
        self.assertAlmostEqual(freq(y), 880, delta=2)
        self.assertAlmostEqual(len(y) / len(x), .5, delta=.01)
        y = aplicar(x, {"tom_fixo": 7})
        self.assertAlmostEqual(freq(y), 659.3, delta=3)
        self.assertAlmostEqual(len(y) / len(x), 1, delta=.01)
        y = aplicar(x, {"velocidade": 2})
        self.assertAlmostEqual(freq(y), 440, delta=2)
        self.assertAlmostEqual(len(y) / len(x), .5, delta=.01)

    def test_corte_filtro_e_loop(self):
        x = tom(200, 2) + tom(6000, 2)
        self.assertEqual(len(aplicar(x, {"cortar": [.5, 1]})), TAXA // 2)
        self.assertAlmostEqual(freq(aplicar(x, {"corta_graves": 1500})), 6000, delta=3)
        y = aplicar(np.random.default_rng(1).normal(0, .1, (TAXA * 2, 1)), {"loop": .3})
        self.assertEqual(len(y), TAXA * 2 - int(.3 * TAXA))
        with self.assertRaises(ValueError):
            aplicar(x, {"turbo": 1})

    def test_original_fica_e_variacoes_repetem(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            sf.write(d / "a.wav", tom(300, .5), TAXA)
            antes = (d / "a.wav").read_bytes()
            with self.assertRaises(ValueError):
                editar(d / "a.wav", d / "a.wav", {"tom": 1})
            fs = editar(d / "a.wav", d / "b.wav", {"pico": -3}, variacoes=3)
            sons = [sf.read(f)[0] for f in fs]
            self.assertEqual(len({len(s) for s in sons}), 3)
            editar(d / "a.wav", d / "b.wav", {"pico": -3}, variacoes=3, forcar=True)
            np.testing.assert_array_equal(sons[0], sf.read(fs[0])[0])
            with self.assertRaisesRegex(ValueError, "já existe"):
                editar(d / "a.wav", d / "b.wav", {}, variacoes=3)
            # A receita guardada refaz o mesmo arquivo.
            self.assertEqual(main(["editar", str(d / "a.wav"), str(d / "c.wav"), "--receita", str(fs[1].with_suffix(".edicao.json"))]), 0)
            np.testing.assert_array_equal(sf.read(d / "c.wav")[0], sons[1])
            self.assertEqual((d / "a.wav").read_bytes(), antes)


class Registro(unittest.TestCase):
    def test_licenca_e_receita(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            sf.write(d / "x.wav", tom(300, .5), TAXA)
            def rec(**k):
                (d / "r.json").write_text(json.dumps(k), encoding="utf-8")
                return registrar(d / "p", "x", d / "x.wav", d / "r.json")
            base = dict(origem="suno", id="1", modelo="v6-mini", pedido="jiga")
            with self.assertRaisesRegex(ValueError, "grátis"):
                rec(**base, plano="grátis", pode_vender=True)
            with self.assertRaisesRegex(ValueError, "falta"):
                rec(**base)
            self.assertTrue(rec(**base, plano="grátis", pode_vender=False).exists())
            with self.assertRaisesRegex(ValueError, "já existe"):
                rec(**base, plano="grátis", pode_vender=False)


class Limites(unittest.TestCase):
    """Caminho da instalação original escrito dentro de lote, cena ou receita é recusado antes de gravar."""
    def setUp(self):
        self.pasta = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.original, self.saida = self.pasta / "original", self.pasta / "saida"
        self.original.mkdir()
        gravar(self.original / "som.wav", tom(220, .2))
        gravar(self.pasta / "meu.wav", tom(220, .2))
        self.enterContext(mock.patch.dict(os.environ, {"FORJA_PROTEGIDAS": json.dumps([str(self.original)])}))
        self.antes = {p.name: p.read_bytes() for p in self.original.rglob("*")}

    def tearDown(self):
        self.assertEqual({p.name: p.read_bytes() for p in self.original.rglob("*")}, self.antes)
        self.assertFalse(self.saida.exists())

    def json(self, dados):
        p = self.pasta / "pedido.json"
        p.write_text(json.dumps(dados), encoding="utf-8")
        return p

    def test_cena(self):
        for som in ("original/som.wav", str(self.original / "som.wav"), "original/../ORIGINAL/som.wav" if os.name == "nt" else "x/../original/som.wav"):
            for faixa in ({"arquivo": som}, {"arquivo": "meu.wav", "edicao": {"misturar": [[som, 0, 0]]}}):
                with self.subTest(faixa=faixa), self.assertRaisesRegex(ValueError, "instalação original"):
                    misturar(self.json({"segundos": 1, "faixas": [faixa]}), self.saida / "s.wav")
        with self.assertRaisesRegex(ValueError, "instalação original"):
            misturar(self.json({"segundos": 1, "faixas": [{"arquivo": "meu.wav"}]}), self.original / "s.wav")

    def test_lote(self):
        from musica.atuacao import ler_lote
        lote = {"idioma": "en", "vozes": {"v": {"texto": "Hi", "descricao": "calm"}}, "falas": [{"id": "a", "voz": "v", "texto": "Hi"}]}
        ler_lote(self.json(lote))
        fala = lote["falas"][0]
        for ruim in ("../original/a", "C:/a", "sub/a", "..", "a\\b", "nul", "a:b", ""):
            with self.subTest(id=ruim), self.assertRaisesRegex(ValueError, "nome inválido"):
                ler_lote(self.json({**lote, "falas": [{**fala, "id": ruim}]}))
        with self.assertRaisesRegex(ValueError, "nome inválido"):
            ler_lote(self.json({**lote, "vozes": {"../v": lote["vozes"]["v"]}, "falas": []}))
        with self.assertRaisesRegex(ValueError, "semente"):
            ler_lote(self.json({**lote, "falas": [{**fala, "sementes": ["/../../original/x"]}]}))
        with self.assertRaisesRegex(ValueError, "instalação original"):
            ler_lote(self.json({**lote, "vozes": {"v": {"texto": "Hi", "audio": "original/som.wav"}}}))

    def test_receita_de_edicao(self):
        with self.assertRaisesRegex(ValueError, "instalação original"):
            editar(self.pasta / "meu.wav", self.pasta / "novo.wav", {"misturar": [[str(self.original / "som.wav"), 0, 0]]})
        self.assertFalse((self.pasta / "novo.wav").exists())


class Mesa(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        fala = np.vstack([np.zeros((TAXA, 1)), tom(300, 1), np.zeros((2 * TAXA, 1))])
        for nome, x in {"fala": fala, "fundo": tom(150, 1, .1)}.items():
            gravar(self.pasta / f"{nome}.wav", x)

    def cena(self, **muda):
        c = {"segundos": 4, "barramentos": {"musica": {"abaixa_com": "voz", "abaixa_db": 12}},
             "faixas": [{"arquivo": "fala.wav", "barramento": "voz"},
                        {"arquivo": "fundo.wav", "barramento": "musica", "ate": 4}]} | muda
        p = self.pasta / "cena.json"
        p.write_text(json.dumps(c), encoding="utf-8")
        return p

    def test_mistura_grava_pistas_e_cama_sem_voz(self):
        feitos = {p.name for p in misturar(self.cena(lufs=-18), self.pasta / "s.wav")}
        self.assertEqual(feitos, {"s.wav", "s__voz.wav", "s__musica.wav", "s__cama.wav"})
        ficha = json.loads((self.pasta / "s.mesa.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(ficha["lufs"], -18, delta=.5)
        self.assertEqual(ficha["segundos"], 4)

    def test_musica_abaixa_so_durante_a_fala(self):
        pistas, _ = montar(json.loads(self.cena().read_text()), self.pasta)
        m = abaixar_com(pistas["musica"], pistas["voz"], 12)
        rms = lambda x, a: np.sqrt((x[int(a * TAXA):int((a + .3) * TAXA)] ** 2).mean())
        self.assertAlmostEqual(20 * np.log10(rms(m, 1.5) / rms(pistas["musica"], 1.5)), -12, delta=1)
        self.assertAlmostEqual(20 * np.log10(rms(m, .2) / rms(pistas["musica"], .2)), 0, delta=.5)

    def test_compressor_segura_so_o_que_passa(self):
        alto, baixo = np.repeat(tom(300, 1, .8), 2, axis=1), np.repeat(tom(300, 1, .01), 2, axis=1)
        self.assertLess(np.abs(comprimir(alto, -20, 4)[TAXA // 2:]).max(), .4)
        np.testing.assert_allclose(comprimir(baixo, -20, 4), baixo, atol=1e-6)

    def test_erros_explicam(self):
        with self.assertRaisesRegex(ValueError, "não achei"):
            misturar(self.cena(faixas=[{"arquivo": "nada.wav"}], barramentos={}), self.pasta / "s.wav")
        with self.assertRaisesRegex(ValueError, "fora da cena"):
            misturar(self.cena(faixas=[{"arquivo": "fala.wav", "em": 9}], barramentos={}), self.pasta / "s.wav")
        with self.assertRaisesRegex(ValueError, "campo desconhecido"):
            misturar(self.cena(faixas=[{"arquivo": "fala.wav", "volumi": 9}], barramentos={}), self.pasta / "s.wav")


    def test_edicao_relativa_e_ficha_protegida(self):
        receita = self.cena(barramentos={}, faixas=[{"arquivo": "fala.wav",
                            "edicao": {"misturar": [["fundo.wav", -6, 0]]}}])
        saida = self.pasta / "teste.wav"
        saida.with_suffix(".mesa.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "já existe"):
            misturar(receita, saida)
        self.assertFalse(saida.exists())


class Efeitos(unittest.TestCase):
    def test_variacoes_e_receitas(self):
        from musica.criar import criar
        pasta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        pedido = "a book slamming shut"
        arquivos = criar(pedido, pasta / "livro.wav", 2, 7)
        self.assertEqual([p.name for p in arquivos], ["livro_1.wav", "livro_2.wav"])
        for i, p in enumerate(arquivos):
            ficha = json.loads(p.with_suffix(".criar.json").read_text(encoding="utf-8"))
            self.assertEqual(ficha["pedido"], pedido)
            self.assertEqual(ficha["som"], "book/shut")
            self.assertEqual(ficha["semente"], 7 + i)
            self.assertEqual(sf.info(p).samplerate, TAXA)
        with self.assertRaisesRegex(ValueError, "já existe"):
            criar(pedido, arquivos[0])


class Sonoplastia(unittest.TestCase):
    def setUp(self):
        self.pasta = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.base = self.pasta / "base.wav"
        gravar(self.base, tom(300, .25, .1))

    def rodar(self, *args):
        self.assertEqual(main(list(map(str, args))), 0)

    def test_camada_com_atraso_e_repeticao(self):
        antes = self.base.read_bytes()
        a, b = self.pasta / "a.wav", self.pasta / "b.wav"
        self.rodar("editar", self.base, a, "--earshot", "book/shut", -6, .4)
        self.rodar("editar", self.base, b, "--receita", a.with_suffix(".edicao.json"))
        self.assertEqual(antes, self.base.read_bytes())
        self.assertEqual(a.read_bytes(), b.read_bytes())
        x, taxa = sf.read(a)
        self.assertTrue(np.any(x[int(.4 * taxa):]))
        self.assertFalse(np.any(x[int(.3 * taxa):int(.39 * taxa)]))

    def test_modelo_reutilizavel(self):
        a, b = self.pasta / "a.wav", self.pasta / "b.wav"
        self.rodar("remodelar", self.base, a, "--tipo", "spectral", "--ajuste", "length", 1.1)
        self.rodar("remodelar", a.with_suffix(".modelo.json"), b, "--ajuste", "length", 1.1)
        self.assertEqual(a.read_bytes(), b.read_bytes())
        from musica.sonoplastia import comparar
        self.assertAlmostEqual(comparar(a, b)["mel_db"], 0, places=3)

    def test_construir_por_partes(self):
        a, b = self.pasta / "a.wav", self.pasta / "b.wav"
        self.rodar("construir", "closing a book", a, "--parte", "a book shutting", "--parte", "cloth rustling")
        receita = a.with_suffix(".recipe.json")
        self.assertGreaterEqual(len(json.loads(receita.read_text(encoding="utf-8"))["layers"]), 2)
        self.rodar("construir", "closing a book", b, "--receita", receita)
        self.assertEqual(a.read_bytes(), b.read_bytes())


if __name__ == "__main__":
    unittest.main()
