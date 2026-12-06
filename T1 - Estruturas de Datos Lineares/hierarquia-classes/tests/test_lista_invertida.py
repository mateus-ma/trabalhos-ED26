import os
import tempfile
import unittest

from aplicacoes.lista_invertida import ListaInvertida, Ocorrencia
from estruturas import ListaEncadeadaSimples

TEXTO = """A casa é azul.
A Casa, a CASA... e o carro!
Árvore e árvore
"""


class TesteListaInvertida(unittest.TestCase):
    def indice(self, **kw):
        li = ListaInvertida(**kw)
        li.indexa_texto(TEXTO)
        return li

    def test_posicoes_linha_e_palavra(self):
        li = self.indice()
        self.assertEqual(li.ocorrencias("casa"),
                         [Ocorrencia(1, 2), Ocorrencia(2, 2), Ocorrencia(2, 4)])
        self.assertEqual(li.ocorrencias("carro"), [Ocorrencia(2, 7)])
        self.assertEqual(li.ocorrencias("e"), [Ocorrencia(2, 5), Ocorrencia(3, 2)])
        self.assertEqual(li.ocorrencias("é"), [Ocorrencia(1, 3)])      # "é" é outra palavra

    def test_case_insensitive_e_acentos_preservados(self):
        li = self.indice()
        self.assertEqual(li.ocorrencias("CASA"), li.ocorrencias("casa"))
        self.assertEqual(li.ocorrencias("árvore"), [Ocorrencia(3, 1), Ocorrencia(3, 3)])
        self.assertEqual(li.ocorrencias("arvore"), [])           # sem remover acentos
        self.assertIn("Árvore", li)

    def test_palavra_ausente(self):
        li = self.indice()
        self.assertEqual(li.ocorrencias("inexistente"), [])
        self.assertNotIn("inexistente", li)

    def test_estrutura_e_lista_de_listas_encadeadas_simples(self):
        li = self.indice()
        self.assertIsInstance(li._palavras, ListaEncadeadaSimples)
        entrada = li._palavras.consulta_chave("casa")
        self.assertIsInstance(entrada.ocorrencias, ListaEncadeadaSimples)
        self.assertEqual(li.palavras()[:3], ["a", "casa", "é"])     # ordem de primeira aparição

    def test_contadores(self):
        li = self.indice()
        self.assertEqual(len(li), 8)                               # a casa é azul e o carro árvore
        self.assertEqual(li.total_ocorrencias(), 14)               # 4 + 7 + 3 palavras

    def test_ordenacao_alfabetica(self):
        li = self.indice()
        li.ordena_alfabeticamente()
        self.assertEqual(li.palavras(), sorted(li.palavras()))

    def test_variante_com_hash_equivale(self):
        a, b = self.indice(), self.indice(usar_hash=True)
        self.assertEqual(a.palavras(), b.palavras())
        for p in a.palavras():
            self.assertEqual(a.ocorrencias(p), b.ocorrencias(p))

    def test_indexa_arquivo(self):
        with tempfile.TemporaryDirectory() as d:
            caminho = os.path.join(d, "t.txt")
            with open(caminho, "w", encoding="utf-8") as f:
                f.write(TEXTO)
            li = ListaInvertida()
            li.indexa_arquivo(caminho)
            self.assertEqual(li.ocorrencias("casa"), self.indice().ocorrencias("casa"))

    def test_arquivo_de_exemplo_do_repositorio(self):
        raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        li = ListaInvertida()
        li.indexa_arquivo(os.path.join(raiz, "dados", "texto_exemplo.txt"))
        self.assertEqual(li.ocorrencias("item"),
                         [Ocorrencia(2, 6), Ocorrencia(2, 9), Ocorrencia(3, 10)])

    def test_texto_vazio(self):
        li = ListaInvertida()
        li.indexa_texto("")
        self.assertEqual(len(li), 0)


if __name__ == "__main__":
    unittest.main()
