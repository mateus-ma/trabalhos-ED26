"""Funções de hash e conversão de chaves."""
import math
import os
import random
import subprocess
import sys
import unittest

from hashing import (FUNCOES, Divisao, Dobra, Extracao, MeioQuadrado, Multiplicacao, Raiz, Universal,
                     chave_para_inteiro, por_nome, proximo_primo)
from hashing.chaves import PRIMO_MERSENNE
from hashing.funcoes import eh_primo

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TesteFuncoes(unittest.TestCase):
    def test_todas_no_intervalo_e_deterministicas(self):
        rng = random.Random(5)
        chaves = [0, 1, 9, 10, 925000001, 10 ** 18 + 3] + [rng.randrange(10 ** 12) for _ in range(300)]
        for nome in FUNCOES:
            f = por_nome(nome, semente=1) if nome == "universal" else por_nome(nome)
            g = por_nome(nome, semente=1) if nome == "universal" else por_nome(nome)
            for m in (1, 2, 7, 97, 1009, 65_537):
                for k in chaves:
                    i = f(k, m)
                    self.assertTrue(0 <= i < m, msg=f"{nome}({k}, {m}) = {i}")
                    self.assertEqual(i, g(k, m))

    def test_valores_conhecidos(self):
        self.assertEqual(Divisao()(25, 7), 4)
        self.assertEqual(Dobra()(123456789, 1000), (123 + 456 + 789) % 1000)
        self.assertEqual(Dobra(grupo=2)(123456, 1000), 12 + 34 + 56)
        self.assertEqual(MeioQuadrado()(1234, 100), 22)            # 1234² = 1522756 -> "22"
        self.assertEqual(Extracao()(123456, 1000), 456)
        self.assertEqual(Extracao(posicoes=[0, 1, 2])(123456789, 1000), 123)
        self.assertEqual(Extracao(posicoes=[0, 20])(98, 10), 9)     # posição inexistente é ignorada
        self.assertEqual(Raiz()(2, 1000), 414)                     # √2 = 1,41421...
        self.assertEqual(Universal(a=3, b=5)(10, 7), (3 * 10 + 5) % 7)

    def test_multiplicacao_e_raiz_iguais_ao_calculo_em_ponto_flutuante(self):
        a = (math.sqrt(5) - 1) / 2
        for k in range(1, 2000, 37):
            self.assertEqual(Multiplicacao()(k, 1000), int(1000 * ((k * a) % 1)))
            raiz = math.sqrt(k)
            if abs(1000 * (raiz % 1) - round(1000 * (raiz % 1))) > 1e-6:   # longe de um inteiro
                self.assertEqual(Raiz()(k, 1000), int(1000 * (raiz % 1)))

    def test_universal_renovada_e_semente(self):
        f = Universal(semente=42)
        self.assertEqual((f.a, f.b), (Universal(semente=42).a, Universal(semente=42).b))
        g = f.renovada()
        self.assertIsInstance(g, Universal)
        self.assertNotEqual((g.a, g.b), (f.a, f.b))
        self.assertIsInstance(Divisao().renovada(), Universal)
        with self.assertRaises(ValueError):
            Universal(a=0)

    def test_erros(self):
        with self.assertRaises(ValueError):
            por_nome("sha256")
        with self.assertRaises(ValueError):
            Divisao()(5, 0)
        with self.assertRaises(ValueError):
            Divisao()(-1, 5)

    def test_primos(self):
        self.assertEqual([n for n in range(20) if eh_primo(n)], [2, 3, 5, 7, 11, 13, 17, 19])
        self.assertEqual(proximo_primo(100), 101)
        self.assertEqual(proximo_primo(0), 2)


class TesteChaves(unittest.TestCase):
    def test_conversoes(self):
        self.assertEqual(chave_para_inteiro(925000001), 925000001)
        self.assertEqual(chave_para_inteiro(-5), 5)
        self.assertNotEqual(chave_para_inteiro("ab"), chave_para_inteiro("ba"))
        self.assertNotEqual(chave_para_inteiro(("a", "b")), chave_para_inteiro(("b", "a")))
        self.assertTrue(0 <= chave_para_inteiro("ação" * 100) < PRIMO_MERSENNE)
        for invalida in (True, 2.5, None, {"a": 1}):
            with self.assertRaises(TypeError):
                chave_para_inteiro(invalida)

    def test_independe_do_pythonhashseed(self):
        """O hash() embutido de str muda a cada execução; a conversão da tabela não."""
        codigo = "from hashing import chave_para_inteiro as c; print(c(('Ana Silva', 'Estatística')))"
        saidas = set()
        for semente in ("1", "2", "3"):
            r = subprocess.run([sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True,
                               env={**os.environ, "PYTHONHASHSEED": semente}, check=True)
            saidas.add(r.stdout.strip())
        self.assertEqual(len(saidas), 1)


if __name__ == "__main__":
    unittest.main()
