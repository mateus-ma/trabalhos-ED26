"""Contrato da TabelaHash: os mesmos testes para os seis métodos de colisão."""
import random
import unittest

from hashing import (ChaveDuplicadaError, ChaveNaoEncontradaError, Divisao, Dobra, Extracao,
                     MeioQuadrado, Multiplicacao, PoliticaRehash, Raiz, TabelaCheiaError,
                     TabelaEncadeamentoExterior, TabelaEnderecamentoAberto, Universal, cria_tabela)
from hashing.base import REMOVIDO


class Contrato:
    """Mixin: ``METODO`` define qual tabela é testada."""
    METODO = None

    def nova(self, **kw):
        return cria_tabela(self.METODO, **kw)

    # ------------------------------------------------------------ básico
    def test_insere_busca_remove(self):
        t = self.nova()
        self.assertTrue(t.insere(120066108, "Gabriel"))
        self.assertTrue(t.insere(123224894, "Mateus"))
        self.assertEqual(len(t), 2)
        self.assertEqual(t.busca(120066108), "Gabriel")
        self.assertIn(123224894, t)
        self.assertNotIn(999, t)
        self.assertEqual(t.remove(120066108), "Gabriel")
        self.assertNotIn(120066108, t)
        self.assertEqual(len(t), 1)

    def test_chave_ausente(self):
        t = self.nova()
        with self.assertRaises(ChaveNaoEncontradaError):
            t.busca(1)
        with self.assertRaises(KeyError):                # também é KeyError
            t.remove(1)
        self.assertIsNone(t.busca(1, None))
        self.assertEqual(t.remove(1, "x"), "x")

    def test_chave_repetida_politicas(self):
        t = self.nova()
        t.insere("k", 1)
        with self.assertRaises(ChaveDuplicadaError):
            t.insere("k", 2)
        self.assertFalse(t.insere("k", 2, se_existir="ignora"))
        self.assertEqual(t.busca("k"), 1)
        self.assertFalse(t.insere("k", 3, se_existir="substitui"))
        self.assertEqual(t.busca("k"), 3)
        self.assertEqual(len(t), 1)
        self.assertEqual(t.stats.duplicatas, 3)
        with self.assertRaises(ValueError):
            t.insere("z", 0, se_existir="talvez")

    def test_ao_duplicar_recebe_a_entrada_existente(self):
        t = self.nova()
        vistos = []
        t.ao_duplicar = lambda entrada, chave, dado: vistos.append((entrada.dado, chave, dado))
        t.insere(("a", "b"), "primeiro")
        t.insere(("a", "b"), "segundo", se_existir="ignora")
        self.assertEqual(vistos, [("primeiro", ("a", "b"), "segundo")])

    def test_mapeamento_e_iteracao(self):
        t = self.nova()
        for i in range(30):
            t[i] = i * i
        t[5] = -1
        del t[7]
        self.assertEqual(t[5], -1)
        self.assertEqual(sorted(t), [i for i in range(30) if i != 7])
        self.assertEqual(dict(t.itens())[29], 841)
        t.limpa()
        self.assertEqual(len(t), 0)
        self.assertEqual(list(t), [])

    def test_tipos_de_chave(self):
        t = self.nova()
        chaves = [0, 7, -7, 10 ** 30, "", "ação", ("dre", 1), (1, ("x", 2))]
        for i, c in enumerate(chaves):
            t.insere(c, i)
        for i, c in enumerate(chaves):
            self.assertEqual(t.busca(c), i)
        with self.assertRaises(TypeError):
            t.insere(True, 0)
        with self.assertRaises(TypeError):
            t.insere(3.5, 0)

    def test_chaves_diferentes_com_o_mesmo_inteiro(self):
        t = self.nova()                                  # 7 e -7 viram o mesmo inteiro: colisão, não duplicata
        t.insere(7, "positivo")
        t.insere(-7, "negativo")
        self.assertEqual((t.busca(7), t.busca(-7)), ("positivo", "negativo"))
        self.assertEqual(t.stats.duplicatas, 0)

    # ------------------------------------------------------------ colisões e remoção
    def test_todas_as_chaves_no_mesmo_endereco(self):
        t = self.nova(capacidade=31, funcao=Extracao(posicoes=[0]), redimensiona=False)
        chaves = [int(f"1{i:03d}") for i in range(12)]   # extração do 1º dígito: todas em h = 1
        for c in chaves:
            t.insere(c, c)
        for c in chaves:
            self.assertEqual(t.busca(c), c)
        self.assertEqual(t.stats.colisoes, 11)
        t.remove(chaves[3])
        t.remove(chaves[0])
        for c in chaves[1:3] + chaves[4:]:               # a busca atravessa as posições removidas
            self.assertEqual(t.busca(c), c)
        t.insere(chaves[0], "de volta")
        self.assertEqual(t.busca(chaves[0]), "de volta")
        self.assertEqual(len(t), 11)

    def test_crescimento_automatico(self):
        t = self.nova(capacidade=5)
        for i in range(500):
            t.insere(i * 7919, i)
        self.assertEqual(len(t), 500)
        self.assertLessEqual(t.fator_carga, t.carga_max)
        self.assertGreater(t.stats.redimensionamentos, 0)
        self.assertTrue(all(e.tipo == "redimensionamento" for e in t.eventos))
        for i in range(500):
            self.assertEqual(t.busca(i * 7919), i)

    def test_sem_redimensionar_lanca_tabela_cheia(self):
        t = self.nova(capacidade=3, redimensiona=False)
        if self.METODO == "exterior":
            for i in range(50):                          # encadeamento exterior nunca enche
                t.insere(i, i)
            self.assertEqual(len(t), 50)
            return
        with self.assertRaises(TabelaCheiaError):
            for i in range(50):
                t.insere(i, i)

    def test_modelo_aleatorio_contra_dict(self):
        rng = random.Random(self.METODO)
        for funcao in (Divisao(), Multiplicacao(), Dobra(), MeioQuadrado(), Extracao(), Raiz(),
                       Universal(semente=1)):
            t, modelo = self.nova(capacidade=7, funcao=funcao), {}
            for _ in range(700):
                op = rng.random()
                c = rng.randrange(200) * rng.choice([1, 1009])
                if op < 0.5:
                    self.assertEqual(t.insere(c, op, se_existir="substitui"), c not in modelo)
                    modelo[c] = op
                elif op < 0.75:
                    self.assertEqual(t.remove(c, None), modelo.pop(c, None))
                else:
                    self.assertEqual(t.busca(c, None), modelo.get(c))
                self.assertEqual(len(t), len(modelo))
            self.assertEqual(sorted(t), sorted(modelo), msg=repr(funcao))
            for c, v in modelo.items():
                self.assertEqual(t.busca(c), v)

    def test_muitas_remocoes_limpam_lapides(self):
        t = self.nova(capacidade=101)
        for i in range(60):
            t.insere(i, i)
        for i in range(55):
            t.remove(i)
        self.assertEqual(sorted(t), list(range(55, 60)))
        armazenamento = getattr(t, "_t")
        planos = [x for b in armazenamento for x in (b if isinstance(b, list) else [b])]
        self.assertLessEqual(sum(1 for x in planos if x is REMOVIDO), t.capacidade_total // 4 + 1)

    # ------------------------------------------------------------ medidas e política
    def test_estatisticas_e_custos(self):
        t = self.nova(capacidade=101, redimensiona=False)
        for i in range(40):
            t.insere(i, None)
        t.insere(5, None, se_existir="ignora")
        s = t.stats
        self.assertEqual((s.insercoes, s.duplicatas), (40, 1))
        self.assertGreaterEqual(s.media_sondagens_insercao, 1)
        self.assertGreaterEqual(t.custo_medio_busca(), 1)
        self.assertGreaterEqual(t.maior_custo_busca(), 1)
        self.assertGreaterEqual(t.sondagens_de(3), 1)
        t.busca(3)
        self.assertEqual(s.buscas, 1)
        self.assertGreaterEqual(s.media_sondagens_busca, 1)

    def test_funcao_ruim_e_trocada_pela_politica(self):
        ruim = Extracao(posicoes=[0, 1, 2])              # DRE "1AA......": poucos endereços
        politica = PoliticaRehash(custo_max=4, janela=32)
        t = self.nova(capacidade=4001, funcao=ruim, politica=politica)
        dres = [int(f"1{ano}{i:06d}") for ano in (20, 21, 22) for i in range(0, 400_000, 1000)]
        for d in dres:
            t.insere(d, None)
        if self.METODO == "duplo":
            # O passo do duplo hash (1 + k mod (m-2)) vem da chave, não da função ruim: chaves com a
            # mesma origem seguem sequências diferentes, o custo fica baixo e a troca não é necessária.
            self.assertEqual(t.stats.trocas_de_funcao, 0)
        else:
            self.assertGreaterEqual(t.stats.trocas_de_funcao, 1)
            self.assertIsInstance(t.funcao, Universal)
        self.assertLess(t.custo_medio_busca(), 4)
        for d in dres:
            self.assertIn(d, t)


class TesteLinear(Contrato, unittest.TestCase):
    METODO = "linear"


class TesteQuadratica(Contrato, unittest.TestCase):
    METODO = "quadratica"

    def test_carga_maxima_padrao_eh_meio(self):
        self.assertEqual(self.nova().carga_max, 0.5)


class TesteDuplo(Contrato, unittest.TestCase):
    METODO = "duplo"


class TesteExterior(Contrato, unittest.TestCase):
    METODO = "exterior"

    def test_maior_cadeia(self):
        t = TabelaEncadeamentoExterior(capacidade=11, funcao=Extracao(posicoes=[0]), redimensiona=False)
        for i in range(10):
            t.insere(int(f"7{i}"), None)
        self.assertEqual(t.maior_cadeia(), 10)


class TesteInterior(Contrato, unittest.TestCase):
    METODO = "interior"

    def test_porao_existe(self):
        t = self.nova(capacidade=101)
        self.assertGreater(t.capacidade_total, t.m)


class TesteBaldes(Contrato, unittest.TestCase):
    METODO = "baldes"

    def test_capacidade_total_conta_as_posicoes_dos_baldes(self):
        t = cria_tabela("baldes", capacidade=11, tamanho_balde=3)
        self.assertEqual(t.capacidade_total, 33)
        with self.assertRaises(ValueError):
            cria_tabela("baldes", tamanho_balde=0)


class TesteCriacao(unittest.TestCase):
    def test_parametros_invalidos(self):
        with self.assertRaises(ValueError):
            cria_tabela("arvore")
        with self.assertRaises(ValueError):
            cria_tabela("linear", capacidade=0)
        with self.assertRaises(ValueError):
            TabelaEnderecamentoAberto(sondagem="cubica")
        for kw in ({"carga_max": 0}, {"custo_max": 0.5}, {"janela": 0}, {"crescimento": 1}):
            with self.assertRaises(ValueError):
                PoliticaRehash(**kw)

    def test_capacidade_vira_primo_e_repr(self):
        t = cria_tabela("linear", capacidade=100)
        self.assertEqual(t.m, 101)
        self.assertIn("m=101", repr(t))


if __name__ == "__main__":
    unittest.main()
