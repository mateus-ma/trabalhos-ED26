"""Correções do editor (concatenação atômica, desenho sem trocar o backend) e
testes funcionais da interface de terminal (aplicacoes/terminal_figuras.py)."""
import io
import os
import tempfile
import unittest
from unittest import mock

from aplicacoes.editor_figuras import EditorDeFiguras
from aplicacoes.terminal_figuras import TerminalDeFiguras, main

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(RAIZ, "dados", "figuras_exemplo.csv")
QUADRADO = [(0, 0), (1, 0), (1, 1), (0, 1)]


def coords(fig):
    return [tuple(p) for p in fig.pontos]


class TesteConcatenacaoAtomica(unittest.TestCase):
    def setUp(self):
        self.ed = EditorDeFiguras()
        self.ed.carrega_arquivo(CSV)

    def test_nome_repetido_nao_apaga_as_originais(self):
        antes = self.ed.nomes()
        with self.assertRaises(ValueError):
            self.ed.concatena("quadradoA", "quadradoB", 1, 3, "triangulo", remove_originais=True)
        self.assertEqual(self.ed.nomes(), antes)

    def test_concatenacao_invalida_nao_apaga_as_originais(self):
        antes = self.ed.nomes()
        with self.assertRaises(ValueError):            # FiguraInvalidaError: figura aberta
            self.ed.concatena("quadradoA", "caminho", 1, 0, "z", remove_originais=True)
        self.assertEqual(self.ed.nomes(), antes)

    def test_nome_novo_pode_reaproveitar_o_de_uma_original_removida(self):
        nova = self.ed.concatena("quadradoA", "quadradoB", 1, 3, "quadradoA", remove_originais=True)
        self.assertEqual(len(nova), 8)
        self.assertEqual(self.ed.nomes(), ["triangulo", "caminho", "quadradoA"])

    def test_sem_remover_o_nome_de_uma_original_continua_proibido(self):
        with self.assertRaises(ValueError):
            self.ed.concatena("quadradoA", "quadradoB", 1, 3, "quadradoA")
        self.assertEqual(len(self.ed), 4)


class TesteDesenhoEmArquivo(unittest.TestCase):
    def setUp(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib não instalado")

    def test_salvar_em_arquivo_nao_troca_o_backend(self):
        import matplotlib
        antes = matplotlib.get_backend()
        ed = EditorDeFiguras()
        ed.cria("A", QUADRADO)
        with tempfile.TemporaryDirectory() as d:
            ed.desenha(os.path.join(d, "a.png"))
            self.assertEqual(matplotlib.get_backend(), antes)
            ed.desenha(os.path.join(d, "b.png"), indices=True)
            self.assertGreater(os.path.getsize(os.path.join(d, "b.png")), 1000)
        self.assertEqual(matplotlib.get_backend(), antes)

    def test_desenho_de_editor_vazio(self):
        with tempfile.TemporaryDirectory() as d:
            EditorDeFiguras().desenha(os.path.join(d, "vazio.png"))
            self.assertTrue(os.path.exists(os.path.join(d, "vazio.png")))


class TesteTerminal(unittest.TestCase):
    """Sessões completas de uso, como se digitadas por uma pessoa."""

    def sessao(self, comandos, editor=None):
        entrada = io.StringIO("\n".join(comandos) + "\n")
        saida = io.StringIO()
        t = TerminalDeFiguras(editor, stdin=entrada, stdout=saida)
        t.cmdloop()
        return t.editor, saida.getvalue()

    def test_fluxo_completo_do_editor(self):
        ed, saida = self.sessao([
            "cria caminho aberta 0,3 1,4 2,3 3,4",
            "cria A fechada 0,0 1,0 1,1 0,1",
            "altera caminho 3 3 5",
            "translada caminho 0 1",
            "cria B fechada 2,0 3,0 3,1 2,1",
            "concatena A B 1 3 A+B",
            "cria Q fechada 0,0 1,0 1,1 0,1",
            "sweep Q 1 0,0 1,1 2,-1 3,2 4,3 5,1",
            "escala B 2",
            "lista",
            "sair",
        ])
        self.assertNotIn("erro", saida)
        self.assertEqual(ed.nomes(), ["caminho", "A", "B", "A+B", "Q"])
        self.assertFalse(ed.figura("caminho").fechada)
        self.assertEqual(coords(ed.figura("caminho")), [(0, 4), (1, 5), (2, 4), (3, 6)])
        self.assertEqual(len(ed.figura("A+B")), 8)
        self.assertEqual(len(ed.figura("Q")), 14)
        self.assertAlmostEqual(ed.figura("Q").area(), 6)
        self.assertAlmostEqual(ed.perimetro("B"), 8)
        self.assertIn("Q (fechada, 14 vértices", saida)

    def test_mostra_numera_vertices_e_arestas(self):
        _, saida = self.sessao(["cria A fechada 0,0 1,0 1,1 0,1", "mostra A",
                                "cria c aberta 0,0 1,0 1,1", "mostra c"])
        self.assertIn("1: (1, 0)", saida)
        self.assertIn("1: (1, 0) -> (1, 1)", saida)
        self.assertIn("3: (0, 1) -> (0, 0)", saida)        # aresta de fecho da fechada
        self.assertEqual(saida.count("->"), 4 + 2)          # aberta não tem fecho

    def test_erros_nao_interrompem_nem_alteram(self):
        ed, saida = self.sessao([
            "cria A fechada 0,0 1,0 1,1 0,1",
            "cria X fechada 0,0 1,1 1,0 0,1",        # linhas se cruzando
            "cria Y redonda 0,0 1,0 1,1",            # tipo inválido
            "cria Z fechada 0,0 1;0 1,1",            # ponto mal formado
            "altera A 9 0 0",                        # vértice inexistente
            "altera A 2 0.5 -1",                     # cruzaria uma aresta
            "translada A um 0",                      # número inválido
            "sweep A 2 0,0 0,-2",                    # varre para dentro da figura
            "remove nada",                           # nome inexistente
            "concatena A A 1 3",                     # sobreposição
            "voa A",                                 # comando desconhecido
            "cria",                                  # faltam argumentos
            "lista",
        ])
        self.assertEqual(saida.count("erro:"), 10)          # + 1 "comando desconhecido"
        self.assertIn("comando desconhecido: 'voa'", saida)
        self.assertIn("uso: cria", saida)
        self.assertEqual(ed.nomes(), ["A"])
        self.assertEqual(coords(ed.figura("A")), [(0, 0), (1, 0), (1, 1), (0, 1)])

    def test_concatena_com_remocao_e_ordena(self):
        ed, saida = self.sessao([
            f'carrega "{CSV}"',
            "concatena quadradoA quadradoB 1 3 R --remove",
            "ordena",
            "perimetro R",
        ])
        self.assertIn("4 figura(s) carregada(s)", saida)
        self.assertNotIn("quadradoA", ed.nomes())
        self.assertEqual(ed.nomes()[-1], "R")                # maior perímetro (8)
        self.assertIn("perímetro de R: 8", saida)

    def test_salva_exporta_e_recarrega(self):
        with tempfile.TemporaryDirectory() as d:
            csv, svg = os.path.join(d, "fig s.csv"), os.path.join(d, "fig.svg")
            _, saida = self.sessao(["cria A fechada 0,0 1,0 1,1 0,1",
                                    "cria c aberta 0,0 2,1",
                                    f'salva "{csv}"', f'exporta "{svg}"', f'exporta "{svg}" A',
                                    "exporta fig.pdf"])
            self.assertIn("2 figura(s) gravada(s)", saida)
            self.assertIn("deve ser .svg ou .png", saida)
            with open(svg, encoding="utf-8") as f:
                self.assertIn("<polygon", f.read())
            ed, _ = self.sessao([f'carrega "{csv}"'])
            self.assertEqual(ed.nomes(), ["A", "c"])
            self.assertFalse(ed.figura("c").fechada)

    def test_exporta_png(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("matplotlib não instalado")
        with tempfile.TemporaryDirectory() as d:
            png = os.path.join(d, "fig.png")
            _, saida = self.sessao(["cria A fechada 0,0 1,0 1,1 0,1", f'exporta "{png}"'])
            self.assertIn("gravado", saida)
            self.assertGreater(os.path.getsize(png), 1000)

    def test_desenha_chama_o_editor_com_indices(self):
        with mock.patch.object(EditorDeFiguras, "desenha") as desenha:
            self.sessao(["cria A fechada 0,0 1,0 1,1 0,1", "desenha", "desenha A"])
        self.assertEqual(desenha.call_args_list,
                         [mock.call(nomes=None, indices=True), mock.call(nomes=["A"], indices=True)])

    def test_ajuda_linha_vazia_e_fim_da_entrada(self):
        _, saida = self.sessao(["ajuda", "", "?"])         # termina por fim da entrada (EOF)
        self.assertEqual(saida.count("concatena <a> <b>"), 2)
        self.assertNotIn("erro", saida)

    def test_main_carrega_arquivos_da_linha_de_comando(self):
        saida = io.StringIO()
        with mock.patch.object(TerminalDeFiguras, "cmdloop") as laco, \
                mock.patch("sys.stdout", saida):
            main([CSV])
        laco.assert_called_once()
        self.assertIn("4 figura(s) carregada(s)", saida.getvalue())


if __name__ == "__main__":
    unittest.main()
