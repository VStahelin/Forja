"""Testes da Forja de Áudio. Na raiz: npm run forge -- audio testar"""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from musica import Musica, acorde, nota
from musica.cli import INSTRUMENTOS, main
from musica.conferir import conferir
from musica.editar import aplicar, editar, gravar
from musica.instrumentos import TAXA, Banco
from musica.medieval import DANCAS, acompanhar, graus, percussao, segunda_voz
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

    @unittest.skipIf(os.name == "nt", "o programa de mentira é um script de shell")
    def test_atuar(self):
        from musica.atuacao import atuar
        from musica.direcao import completar
        with tempfile.TemporaryDirectory() as d:
            som, falso = Path(d) / "x.wav", Path(d) / "voxcpm"
            sf.write(som, np.sin(np.arange(48000) * .03) * .2, 48000)
            falso.write_text(f'#!/bin/sh\necho "$@" > {d}/args\nwhile [ "$1" != "--output" ]; do shift; done\ncp {som} "$2"\n')
            falso.chmod(0o755)
            antes = os.environ.get("FORGE_VOXCPM")
            os.environ["FORGE_VOXCPM"] = str(falso)
            try:
                ficha = {"quem": "Rei velho", "frases": [completar("Ah..."), completar("Voltou.")]}
                y, r = atuar(ficha, 7)
                args = (Path(d) / "args").read_text()
                self.assertIn("design --text Ah... Voltou. --control Rei velho --seed 7", args)
                self.assertAlmostEqual(len(y) / TAXA, 1, delta=.1)
                self.assertEqual((r["semente"], r["pode_vender"]), (7, True))
                atuar(ficha, 7, som)
                self.assertIn("clone", (Path(d) / "args").read_text())
                with self.assertRaises(ValueError):
                    atuar({"frases": ficha["frases"]})
            finally:
                os.environ.pop("FORGE_VOXCPM") if antes is None else os.environ.update(FORGE_VOXCPM=antes)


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


if __name__ == "__main__":
    unittest.main()
