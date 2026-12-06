import os
import tempfile
import unittest

from aplicacoes.editor_figuras import EditorDeFiguras
from aplicacoes.figura import Figura, FiguraInvalidaError
from aplicacoes.geometria import Ponto, tem_autointerseccao
from estruturas import ChaveNaoEncontradaError, ListaCircularDupla, ListaEncadeadaDupla

QUADRADO = [(0, 0), (1, 0), (1, 1), (0, 1)]
QUADRADO_F = [(float(x), float(y)) for x, y in QUADRADO]
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def coords(fig):
    return [tuple(p) for p in fig.pontos]


class TesteFigura(unittest.TestCase):
    def test_estruturas_usadas(self):
        self.assertIsInstance(Figura("q", QUADRADO).pontos, ListaCircularDupla)
        self.assertIsInstance(Figura("c", QUADRADO, fechada=False).pontos, ListaEncadeadaDupla)
        self.assertNotIsInstance(Figura("c", QUADRADO, fechada=False).pontos, ListaCircularDupla)

    def test_perimetro(self):
        self.assertAlmostEqual(Figura("q", QUADRADO).perimetro(), 4)
        self.assertAlmostEqual(Figura("t", [(0, 0), (4, 0), (0, 3)]).perimetro(), 12)
        self.assertAlmostEqual(Figura("a", [(0, 0), (4, 0), (4, 3)], False).perimetro(), 7)  # sem fecho
        self.assertAlmostEqual(Figura("q", QUADRADO).area(), 1)

    def test_ultimo_igual_ao_primeiro_indica_fechada(self):
        f = Figura("t", [(0, 0), (2, 0), (1, 1), (0, 0)])
        self.assertEqual(len(f), 3)
        self.assertTrue(f.fechada)

    def test_rejeita_figuras_invalidas(self):
        with self.assertRaises(FiguraInvalidaError):
            Figura("gravata", [(0, 0), (1, 1), (1, 0), (0, 1)])         # arestas se cruzam
        with self.assertRaises(FiguraInvalidaError):
            Figura("dois", [(0, 0), (1, 1)])                            # fechada com 2 pontos
        with self.assertRaises(FiguraInvalidaError):
            Figura("dobra", [(0, 0), (2, 0), (1, 0)], fechada=False)    # volta sobre si mesma
        with self.assertRaises(FiguraInvalidaError):
            Figura("zero", [(0, 0), (0, 0), (1, 1)], fechada=False)     # aresta de comprimento 0
        with self.assertRaises(FiguraInvalidaError):
            Figura("aberta_cruzada", [(0, 0), (2, 2), (2, 0), (0, 2)], fechada=False)
        Figura("aberta_ok", [(0, 0), (2, 2), (2, 0)], fechada=False)

    def test_autointerseccao_helper(self):
        pts = [Ponto(*p) for p in [(0, 0), (4, 0), (4, 4), (0, 4)]]
        self.assertFalse(tem_autointerseccao(pts, True))
        self.assertFalse(tem_autointerseccao(pts, False))

    # --- translação --------------------------------------------------------
    def test_translada_figura_toda(self):
        f = Figura("q", QUADRADO)
        f.transladar(2, 3)
        self.assertEqual(coords(f), [(2, 3), (3, 3), (3, 4), (2, 4)])
        self.assertAlmostEqual(f.perimetro(), 4)

    def test_translada_vertice_e_subsequencia(self):
        f = Figura("q", QUADRADO)
        f.transladar(0.5, 0.5, 2)                                   # só o vértice 2
        self.assertEqual(coords(f)[2], (1.5, 1.5))
        g = Figura("r", [(0, 0), (2, 0), (2, 1), (0, 1)])
        g.transladar(0, 1, 2, 3)                                    # lado superior sobe
        self.assertEqual(coords(g), [(0, 0), (2, 0), (2, 2), (0, 2)])

    def test_translacao_invalida_nao_altera_a_figura(self):
        f = Figura("q", QUADRADO)
        with self.assertRaises(FiguraInvalidaError):
            f.transladar(2, 0, 0)           # vértice 0 passa para o outro lado da aresta (1,0)-(1,1)
        self.assertEqual(coords(f), QUADRADO_F)
        with self.assertRaises(IndexError):
            f.transladar(1, 1, 3, 9)
        with self.assertRaises(IndexError):
            f.transladar(1, 1, 3, 1)

    # --- escala --------------------------------------------------------------
    def test_escala(self):
        f = Figura("q", QUADRADO)
        f.escalar(3)
        self.assertAlmostEqual(f.perimetro(), 12)
        self.assertAlmostEqual(f.area(), 9)
        cx = sum(p.x for p in f.pontos) / 4
        self.assertAlmostEqual(cx, 0.5)                              # centro preservado
        g = Figura("q", QUADRADO)
        g.escalar(2, centro=(0, 0))
        self.assertEqual(coords(g), [(0, 0), (2, 0), (2, 2), (0, 2)])
        g.escalar(0.5, centro=Ponto(0, 0))
        self.assertEqual(coords(g), QUADRADO_F)

    def test_escala_de_subsequencia_e_erros(self):
        f = Figura("r", [(0, 0), (2, 0), (2, 1), (0, 1)])
        f.escalar(2, 2, 3, centro=(1, 1))
        self.assertEqual(coords(f)[2:], [(3, 1), (-1, 1)])
        with self.assertRaises(FiguraInvalidaError):                 # vértice 0 vai a (2.1, 0): cruza
            Figura("q", QUADRADO).escalar(0.3, 0, 0, centro=(3, 0))
        for fator in (0, -1):
            with self.assertRaises(ValueError):
                Figura("q", QUADRADO).escalar(fator)

    def test_altera_vertice(self):
        f = Figura("q", QUADRADO)
        f.altera_vertice(2, 2, 2)
        self.assertEqual(coords(f)[2], (2, 2))
        with self.assertRaises(FiguraInvalidaError):                 # (0.5,-1) cruza a aresta (0,0)-(1,0)
            f.altera_vertice(2, 0.5, -1)
        self.assertEqual(coords(f)[2], (2, 2))
        with self.assertRaises(IndexError):
            f.altera_vertice(9, 0, 0)

    # --- concatenação (Figura 1) -----------------------------------------------
    def test_concatena_dois_quadrados_em_retangulo_de_8_vertices(self):
        a = Figura("A", QUADRADO)
        b = Figura("B", [(2, 0), (3, 0), (3, 1), (2, 1)])
        r = a.concatena(b, 1, 3)           # aresta (1,0)-(1,1) de A; aresta (2,1)-(2,0) de B
        self.assertEqual(len(r), 8)
        self.assertAlmostEqual(r.perimetro(), 8)                      # retângulo 3 x 1
        self.assertAlmostEqual(r.area(), 3)
        self.assertEqual(len(a), 4)                                   # originais intactas
        self.assertEqual({p for p in coords(r)}, {(0, 0), (1, 0), (2, 0), (3, 0),
                                                  (3, 1), (2, 1), (1, 1), (0, 1)})

    def test_concatena_com_orientacoes_opostas(self):
        a = Figura("A", QUADRADO)                                     # anti-horário
        b = Figura("B", [(2, 0), (2, 1), (3, 1), (3, 0)])             # horário
        r = a.concatena(b, 1, 0)           # aresta (2,0)-(2,1) de B
        self.assertEqual(len(r), 8)
        self.assertAlmostEqual(r.area(), 3)

    def test_concatena_rejeita_casos_invalidos(self):
        a = Figura("A", QUADRADO)
        aberta = Figura("L", [(5, 0), (6, 1)], fechada=False)
        with self.assertRaises(FiguraInvalidaError):
            a.concatena(aberta, 1, 0)
        with self.assertRaises(FiguraInvalidaError):                  # sobreposição
            a.concatena(Figura("C", QUADRADO), 1, 3)
        with self.assertRaises(IndexError):
            a.concatena(Figura("B", QUADRADO), 9, 0)

    # --- sweep (Figura 2) -------------------------------------------------------
    def test_sweep_reto(self):
        f = Figura("q", QUADRADO)
        f.desliza_lado(2, [(0, 0), (0, 2)])         # lado superior sobe 2
        self.assertAlmostEqual(f.area(), 3)
        self.assertAlmostEqual(f.perimetro(), 8)
        self.assertEqual(len(f), 6)

    def test_sweep_descarta_vertices_colineares_da_trajetoria(self):
        f = Figura("q", QUADRADO)
        g = Figura("q", QUADRADO)
        f.desliza_lado(2, [(0, 0), (0, 2)])
        g.desliza_lado(2, [(0, 0), (0, 1), (0, 2)])
        self.assertEqual(coords(f), coords(g))
        h = Figura("q", QUADRADO)
        h.desliza_lado(2, [(0, 0), (0, 1), (0, 2)], simplificar=False)
        self.assertGreater(len(h), len(g))

    def test_sweep_com_trajetoria_em_curva(self):
        f = Figura("q", QUADRADO)
        f.desliza_lado(1, [(0, 0), (2, 0), (3, 2)])  # lado direito acompanha 2 trechos
        self.assertEqual(len(f), 8)
        self.assertAlmostEqual(f.area(), 4)
        self.assertFalse(tem_autointerseccao(f.vertices(), True))

    def test_sweep_em_figura_aberta(self):
        f = Figura("c", [(0, 0), (2, 0), (2, -2)], fechada=False)
        f.desliza_lado(0, [(0, 0), (0, 1)])
        self.assertEqual(coords(f), [(0, 0), (0, 1), (2, 1), (2, 0), (2, -2)])
        g = Figura("c", [(0, 0), (2, 0), (2, 2)], fechada=False)    # próximo lado dobraria sobre o varrido
        with self.assertRaises(FiguraInvalidaError):
            g.desliza_lado(0, [(0, 0), (0, 1)])

    def test_sweep_invalido_nao_altera(self):
        f = Figura("q", QUADRADO)
        with self.assertRaises(FiguraInvalidaError):                 # lado varre para dentro da figura
            f.desliza_lado(2, [(0, 0), (0, -2)])
        self.assertEqual(coords(f), QUADRADO_F)
        f.desliza_lado(2, [(0, 0), (1, 0)])                          # paralelo ao lado: área zero, sem efeito
        self.assertEqual(coords(f), QUADRADO_F)
        with self.assertRaises(ValueError):
            f.desliza_lado(2, [(0, 0)])
        with self.assertRaises(IndexError):
            f.desliza_lado(7, [(0, 0), (0, 1)])


class TesteEditor(unittest.TestCase):
    def setUp(self):
        self.ed = EditorDeFiguras()
        self.ed.carrega_arquivo(os.path.join(RAIZ, "dados", "figuras_exemplo.csv"))

    def test_carrega_arquivo_de_exemplo(self):
        self.assertEqual(self.ed.nomes(), ["quadradoA", "quadradoB", "triangulo", "caminho"])
        self.assertTrue(self.ed.figura("triangulo").fechada)         # auto: último == primeiro
        self.assertEqual(len(self.ed.figura("triangulo")), 3)
        self.assertFalse(self.ed.figura("caminho").fechada)
        self.assertAlmostEqual(self.ed.perimetro("quadradoA"), 4)

    def test_cria_remove_e_duplicata(self):
        self.ed.cria("novo", QUADRADO)
        with self.assertRaises(ValueError):
            self.ed.cria("novo", QUADRADO)
        self.ed.remove("novo")
        with self.assertRaises(ChaveNaoEncontradaError):
            self.ed.figura("novo")
        with self.assertRaises(ChaveNaoEncontradaError):
            self.ed.remove("novo")

    def test_edicoes_via_editor(self):
        self.ed.transladar("quadradoA", 10, 0)
        self.ed.escalar("quadradoB", 2)
        self.assertEqual(coords(self.ed.figura("quadradoA"))[0], (10, 0))
        self.assertAlmostEqual(self.ed.perimetro("quadradoB"), 8)
        self.ed.altera_vertice("triangulo", 2, 6, 5)
        self.ed.desliza_lado("quadradoA", 2, [(0, 0), (0, 1)])
        self.assertEqual(len(self.ed.figura("quadradoA")), 6)

    def test_concatena_pelo_editor(self):
        nova = self.ed.concatena("quadradoA", "quadradoB", 1, 3, "retangulo")
        self.assertEqual(len(nova), 8)
        self.assertIn("retangulo", self.ed.nomes())
        self.ed.concatena("quadradoA", "quadradoB", 1, 3, "r2", remove_originais=True)
        self.assertNotIn("quadradoA", self.ed.nomes())
        self.assertNotIn("quadradoB", self.ed.nomes())

    def test_salva_e_recarrega(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "saida.csv")
            self.ed.salva_arquivo(caminho)
            outro = EditorDeFiguras()
            self.assertEqual(outro.carrega_arquivo(caminho), 4)
            for nome in self.ed.nomes():
                self.assertEqual(coords(outro.figura(nome)), coords(self.ed.figura(nome)))
                self.assertEqual(outro.figura(nome).fechada, self.ed.figura(nome).fechada)

    def test_erros_de_arquivo_indicam_a_linha(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "ruim.csv")
            for conteudo, trecho in (("a; fechada; 0,0; 1,1\n", "linha 1"),
                                     ("# ok\nb; redonda; 0,0; 1,0; 1,1\n", "linha 2"),
                                     ("c; fechada; 0,0; 1; 1,1\n", "mal formado"),
                                     ("d; aberta\n", "esperado"),
                                     ("e; fechada; 0,0; x,1; 1,1\n", "linha 1")):
                with open(caminho, "w", encoding="utf-8") as f:
                    f.write(conteudo)
                with self.assertRaises(ValueError) as cm:
                    EditorDeFiguras().carrega_arquivo(caminho)
                self.assertIn(trecho, str(cm.exception))

    def test_ordena_figuras_por_perimetro(self):
        self.ed.ordena_por_perimetro()
        pers = [self.ed.perimetro(n) for n in self.ed.nomes()]
        self.assertEqual(pers, sorted(pers))
        self.ed.ordena_por_perimetro(reverso=True)
        pers = [self.ed.perimetro(n) for n in self.ed.nomes()]
        self.assertEqual(pers, sorted(pers, reverse=True))

    def test_svg(self):
        svg = self.ed.svg()
        self.assertTrue(svg.startswith("<svg"))
        self.assertEqual(svg.count("<polygon"), 3)
        self.assertEqual(svg.count("<polyline"), 1)
        self.assertIn("quadradoA", svg)
        self.assertIn("<polygon", self.ed.svg(["quadradoA"]))
        self.assertEqual(EditorDeFiguras().svg().count("<polygon"), 0)
        with tempfile.TemporaryDirectory() as d:
            self.ed.exporta_svg(os.path.join(d, "f.svg"))
            self.assertTrue(os.path.getsize(os.path.join(d, "f.svg")) > 100)

    def test_desenha_com_matplotlib(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib não instalado")
        with tempfile.TemporaryDirectory() as d:
            destino = os.path.join(d, "f.png")
            self.ed.desenha(destino)
            self.assertTrue(os.path.getsize(destino) > 1000)


if __name__ == "__main__":
    unittest.main()
