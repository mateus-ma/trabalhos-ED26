"""Deduplicação com tabela hash e a solução por ordenação."""
import io
import os
import random
import tempfile
import unittest
from contextlib import redirect_stdout

from aplicacoes.deduplicacao import (Deduplicador, deduplica_arquivo, deduplica_por_ordenacao, escreve_csv,
                                     le_csv, main, merge_sort, normaliza)
from dados.gerar_dataset import CABECALHO, gera
from hashing import Extracao, PoliticaRehash

CAB = ["dre", "nome", "curso"]
LINHAS = [
    ["1", "Ana Silva", "Estatística"],
    ["2", "Bruno Lima", "Física"],
    ["1", "Ana Silva", "Estatística"],              # exata
    ["3", "Carla Souza", "Química"],
    ["2", "  BRUNO   lima ", "física"],             # formatação
    ["1", "Ana Silva", "Matemática"],               # mesmo DRE, outro curso: não é duplicata do registro
]


class TesteDeduplicador(unittest.TestCase):
    def test_registro_inteiro_normalizado(self):
        for metodo in ("exterior", "interior", "linear", "quadratica", "duplo", "baldes"):
            r = Deduplicador(metodo=metodo).processa(CAB, LINHAS)
            self.assertEqual([l[0] + l[2] for l in r.unicos], ["1Estatística", "2Física", "3Química",
                                                               "1Matemática"], msg=metodo)
            self.assertEqual(r.duplicatas, [(2, 0), (4, 1)], msg=metodo)
            self.assertEqual((r.lidos, r.n_unicos, r.n_duplicatas), (6, 4, 2))
            self.assertEqual(r.estatisticas.duplicatas, 2)
            self.assertEqual(len(r.tabela), 4)                # a tabela é o conjunto sem duplicatas

    def test_sem_normalizar_e_por_colunas(self):
        self.assertEqual(Deduplicador(normalizar=False).processa(CAB, LINHAS).n_unicos, 5)
        por_dre = Deduplicador(colunas=["dre"]).processa(CAB, LINHAS)
        self.assertEqual([l[0] for l in por_dre.unicos], ["1", "2", "3"])
        self.assertEqual(Deduplicador(colunas=[0]).processa(CAB, LINHAS).n_unicos, 3)
        with self.assertRaises(ValueError):
            Deduplicador(colunas=["cpf"]).processa(CAB, LINHAS)
        with self.assertRaises(ValueError):
            Deduplicador().processa(CAB, [["1", "a"]])

    def test_confere_com_o_gabarito_do_gerador(self):
        linhas, gabarito = gera(unicos=800, semente=9)
        r = Deduplicador(metodo="duplo").processa(CABECALHO, linhas)
        self.assertEqual(r.n_unicos, gabarito["unicos"])
        self.assertEqual(r.n_duplicatas, gabarito["duplicatas"])
        self.assertGreater(gabarito["duplicatas_de_formatacao"], 0)

    def test_funcao_ruim_ainda_deduplica_e_e_trocada(self):
        linhas, gabarito = gera(unicos=600, semente=3)
        r = Deduplicador(colunas=["dre"], funcao=Extracao(posicoes=[0]),
                         politica=PoliticaRehash(custo_max=4, janela=16)).processa(CABECALHO, linhas)
        self.assertEqual(r.n_unicos, gabarito["unicos"])
        self.assertGreaterEqual(r.estatisticas.trocas_de_funcao, 1)
        self.assertTrue(any(e.tipo == "troca de funcao" for e in r.eventos))

    def test_normaliza(self):
        self.assertEqual(normaliza("  Ana   SILVA "), "ana silva")


class TesteOrdenacao(unittest.TestCase):
    def test_merge_sort(self):
        rng = random.Random(1)
        for n in (0, 1, 2, 3, 10, 257):
            dados = [rng.randrange(50) for _ in range(n)]
            ordenados, comparacoes = merge_sort(dados)
            self.assertEqual(ordenados, sorted(dados))
            self.assertLessEqual(comparacoes, max(0, n * max(1, (n - 1).bit_length())))

    def test_ordenacao_e_hash_produzem_o_mesmo_resultado(self):
        linhas, _ = gera(unicos=700, semente=4)
        dedup = Deduplicador()
        r = dedup.processa(CABECALHO, linhas)
        unicos, comparacoes = deduplica_por_ordenacao(linhas, dedup.funcao_chave(CABECALHO))
        self.assertEqual([list(x) for x in unicos], r.unicos)
        self.assertGreater(comparacoes, len(linhas))


class TesteArquivos(unittest.TestCase):
    def test_csv_ida_e_volta_e_linha_de_comando(self):
        with tempfile.TemporaryDirectory() as d:
            entrada, saida = os.path.join(d, "e.csv"), os.path.join(d, "sub", "s.csv")
            escreve_csv(entrada, CAB, LINHAS)
            self.assertEqual(le_csv(entrada), (CAB, LINHAS))
            r = deduplica_arquivo(entrada, saida, metodo="baldes")
            self.assertEqual(le_csv(saida)[1], r.unicos)
            texto = io.StringIO()
            with redirect_stdout(texto):
                self.assertEqual(main([entrada, saida, "--colunas", "dre", "--metodo", "linear"]), 0)
            self.assertIn("3 únicos, 3 duplicatas removidas", texto.getvalue())
            vazio = os.path.join(d, "vazio.csv")
            open(vazio, "w").close()
            with self.assertRaises(ValueError):
                le_csv(vazio)


if __name__ == "__main__":
    unittest.main()
