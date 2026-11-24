"""Evidência de defeitos do código-base do professor e de sua correção.

Cada teste executa o código ORIGINAL (``legado/base_professor.py``) e mostra o
defeito; em seguida mostra que a nova ``ListaEncadeadaSimples`` se comporta
corretamente no mesmo cenário.
"""
import json
import os
import unittest

from estruturas import (EstruturaVaziaError, ListaEncadeadaSimples,
                        PosicaoInvalidaError)
from legado.base_professor import ListaEncadeadaSimples as Original

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TesteDefeitosDoCodigoBase(unittest.TestCase):
    def test_insere_apos_o_ultimo_no_nao_atualiza_fim_e_perde_dado(self):
        o = Original()
        for x in (1, 2, 3):
            o.insereNoFim(x)
        o.insereNaPosicao(99, 4)        # logo após o último nó (1-based)
        o.insereNoFim(100)              # 'fim' ficou desatualizado: sobrescreve o 99
        self.assertEqual(o.percorre(), [1, 2, 3, 100])
        self.assertNotIn(99, o.percorre())                       # dado PERDIDO (defeito)

        n = ListaEncadeadaSimples([1, 2, 3])
        n.insere_na_posicao(3, 99)       # mesma intenção, 0-based
        n.insere_no_fim(100)
        self.assertEqual(list(n), [1, 2, 3, 99, 100])             # corrigido

    def test_posicao_inexistente_e_ignorada_em_silencio(self):
        o = Original()
        o.insereNoFim(1)
        o.insereNaPosicao(7, 10)
        o.insereNaPosicao(7, 0)
        self.assertEqual(o.percorre(), [1])                      # nada, sem erro (defeito)
        n = ListaEncadeadaSimples([1])
        with self.assertRaises(PosicaoInvalidaError):
            n.insere_na_posicao(10, 7)

    def test_remover_de_lista_vazia_vaza_attributeerror(self):
        with self.assertRaises(AttributeError):
            Original().deletaDoInicio()                          # exceção sem significado de domínio
        with self.assertRaises(EstruturaVaziaError):
            ListaEncadeadaSimples().remove_do_inicio()

    def test_deleta_do_inicio_deixa_fim_apontando_para_no_removido(self):
        o = Original()
        o.insereNoFim(1)
        o.deletaDoInicio()
        self.assertIsNone(o.inicio)
        self.assertIsNotNone(o.fim)                              # referência pendente (defeito)
        n = ListaEncadeadaSimples([1])
        n.remove_do_inicio()
        self.assertIsNone(n._fim)

    def test_consulta_assume_atributo_chave(self):
        o = Original()
        o.insereNoFim(10)
        with self.assertRaises(AttributeError):
            o.consulta(10)                                       # lista de inteiros quebra
        self.assertEqual(ListaEncadeadaSimples([10]).consulta_chave(10), 10)

    def test_posicoes_1_based_vs_0_based(self):
        o = Original()
        for x in (30, 20, 10):
            o.insereNoInicio(x)
        o.insereNaPosicao(15, 3)                                 # "terceira posição"
        self.assertEqual(o.percorre(), [10, 20, 15, 30])         # índice 2 em Python
        n = ListaEncadeadaSimples([10, 20, 30])
        n.insere_na_posicao(2, 15)
        self.assertEqual(list(n), [10, 20, 15, 30])

    def test_notebook_da_lista_dupla_esta_truncado(self):
        """A célula de código do notebook termina dentro de uma docstring aberta."""
        with open(os.path.join(RAIZ, "legado", "ListaEncadeadaDupla_01.ipynb"),
                  encoding="utf-8") as f:
            nb = json.load(f)
        codigo = "".join(nb["cells"][1]["source"])
        with self.assertRaises(SyntaxError):
            compile(codigo, "ListaEncadeadaDupla_01", "exec")


if __name__ == "__main__":
    unittest.main()
