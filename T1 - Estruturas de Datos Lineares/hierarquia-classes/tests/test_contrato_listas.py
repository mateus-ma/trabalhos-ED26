"""Contrato comum: toda estrutura linear deve passar nestes testes.

O mesmo conjunto roda para ListaEncadeadaSimples, ListaEncadeadaDupla,
ListaCircularDupla, Fila e Deque (um ``TestCase`` por classe, no fim).
"""
import random
import unittest

from estruturas import (ChaveNaoEncontradaError, Deque, EstruturaCheiaError,
                        EstruturaVaziaError, Fila, ListaCircularDupla,
                        ListaEncadeadaDupla, ListaEncadeadaSimples,
                        PosicaoInvalidaError)

from .auxiliares import Pessoa, confere_invariantes


class ContratoLinear:
    classe = None

    def nova(self, itens=(), **kw):
        return self.classe(itens, **kw)

    def ok(self, lista):
        confere_invariantes(self, lista)

    # --- construção, comprimento, vazia/cheia ------------------------------
    def test_vazia(self):
        l = self.nova()
        self.assertEqual(len(l), 0)
        self.assertEqual(l.comprimento(), 0)
        self.assertTrue(l.esta_vazia())
        self.assertFalse(l.esta_cheia())
        self.ok(l)

    def test_constroi_de_iterator_e_de_iteravel(self):
        l = self.nova(x * 2 for x in range(4))            # gerador = iterator
        self.assertEqual(list(l), [0, 2, 4, 6])
        l2 = self.classe.de_iteravel(iter("abc"))
        self.assertEqual(list(l2), ["a", "b", "c"])
        self.assertEqual(l2.comprimento(), 3)
        self.ok(l); self.ok(l2)

    def test_overflow(self):
        l = self.nova([1, 2], capacidade=3)
        self.assertFalse(l.esta_cheia())
        l.insere_no_fim(3)
        self.assertTrue(l.esta_cheia())
        for op in (lambda: l.insere_no_fim(9), lambda: l.insere_no_inicio(9),
                   lambda: l.insere_na_posicao(1, 9)):
            with self.assertRaises(EstruturaCheiaError):
                op()
        self.assertEqual(list(l), [1, 2, 3])
        self.ok(l)

    def test_estende_e_atomico_no_overflow(self):
        l = self.nova([1], capacidade=3)
        with self.assertRaises(EstruturaCheiaError):
            l.estende([2, 3, 4])
        self.assertEqual(list(l), [1])
        with self.assertRaises(EstruturaCheiaError):
            self.nova([1, 2, 3], capacidade=2)

    def test_capacidade_negativa(self):
        with self.assertRaises(ValueError):
            self.nova(capacidade=-1)

    # --- inserção ------------------------------------------------------------
    def test_insere_inicio_fim(self):
        l = self.nova()
        l.insere_no_inicio(2); l.insere_no_inicio(1); l.insere_no_fim(3)
        self.assertEqual(list(l), [1, 2, 3])
        self.ok(l)

    def test_insere_na_posicao(self):
        l = self.nova([1, 3])
        l.insere_na_posicao(1, 2)      # meio
        l.insere_na_posicao(0, 0)      # início
        l.insere_na_posicao(4, 4)      # fim (posição == n)
        self.assertEqual(list(l), [0, 1, 2, 3, 4])
        self.ok(l)
        l.insere_no_fim(5)             # fim continua correto depois de inserir em n
        self.assertEqual(list(l), [0, 1, 2, 3, 4, 5])

    def test_insere_na_posicao_fora_dos_limites(self):
        l = self.nova([1, 2])
        for i in (-1, 3, 100):
            with self.assertRaises(PosicaoInvalidaError):
                l.insere_na_posicao(i, 9)
            with self.assertRaises(IndexError):          # compatível com Python
                l.insere_na_posicao(i, 9)
        with self.assertRaises(TypeError):
            l.insere_na_posicao("1", 9)
        self.assertEqual(list(l), [1, 2])
        self.ok(l)

    def test_insere_em_vazia_posicao_zero(self):
        l = self.nova()
        l.insere_na_posicao(0, "x")
        self.assertEqual(list(l), ["x"])
        with self.assertRaises(PosicaoInvalidaError):
            self.nova().insere_na_posicao(1, "x")

    def test_insere_antes_depois_da_chave(self):
        l = self.nova([10, 20, 30])
        l.insere_antes_da_chave(20, 15)
        l.insere_depois_da_chave(30, 35)       # depois do último
        l.insere_antes_da_chave(10, 5)         # antes do primeiro
        self.assertEqual(list(l), [5, 10, 15, 20, 30, 35])
        self.ok(l)

    def test_insere_chave_ausente(self):
        l = self.nova([1, 2])
        with self.assertRaises(ChaveNaoEncontradaError):
            l.insere_antes_da_chave(99, 0)
        with self.assertRaises(LookupError):
            l.insere_depois_da_chave(99, 0)
        l.insere_depois_da_chave(99, 7, se_ausente="fim")
        l.insere_antes_da_chave(99, 8, se_ausente="fim")
        self.assertEqual(list(l), [1, 2, 7, 8])
        with self.assertRaises(ValueError):
            l.insere_antes_da_chave(99, 0, se_ausente="ignora")

    def test_insere_com_chave_de_objeto(self):
        l = self.nova([Pessoa(1, "a"), Pessoa(2, "b")])
        l.insere_depois_da_chave(1, Pessoa(9, "novo"))
        self.assertEqual([p.chave for p in l], [1, 9, 2])

    # --- atualização -----------------------------------------------------------
    def test_atualiza_posicao_e_chave(self):
        l = self.nova([1, 2, 3])
        self.assertEqual(l.atualiza_posicao(1, 20), 2)
        self.assertEqual(l.atualiza_chave(3, 30), 3)
        self.assertEqual(list(l), [1, 20, 30])
        with self.assertRaises(PosicaoInvalidaError):
            l.atualiza_posicao(3, 0)
        with self.assertRaises(PosicaoInvalidaError):
            l.atualiza_posicao(-1, 0)
        with self.assertRaises(ChaveNaoEncontradaError):
            l.atualiza_chave(99, 0)
        self.ok(l)

    def test_atualiza_chave_de_objeto(self):
        l = self.nova([Pessoa(1, "Ana"), Pessoa(2, "Bia")])
        l.atualiza_chave(2, Pessoa(2, "Beatriz"))
        self.assertEqual(l.consulta_chave(2).nome, "Beatriz")

    # --- remoção / recuperação -------------------------------------------------
    def test_remove_inicio_fim(self):
        l = self.nova([1, 2, 3, 4])
        self.assertEqual(l.remove_do_inicio(), 1)
        self.assertEqual(l.remove_do_fim(), 4)
        self.assertEqual(list(l), [2, 3])
        self.ok(l)
        self.assertEqual(l.recupera_do_inicio(), 2)
        self.assertEqual(l.recupera_do_fim(), 3)
        self.assertTrue(l.esta_vazia())
        self.ok(l)

    def test_underflow(self):
        l = self.nova()
        for op in (l.remove_do_inicio, l.remove_do_fim, l.consulta_inicio,
                   l.consulta_fim, l.recupera_do_inicio, l.recupera_do_fim):
            with self.assertRaises(EstruturaVaziaError):
                op()

    def test_remove_ultimo_elemento_zera_ponteiros(self):
        l = self.nova([1])
        l.remove_do_fim()
        self.ok(l)
        l.insere_no_fim(2); l.insere_no_inicio(1)
        self.assertEqual(list(l), [1, 2])
        self.ok(l)

    def test_remove_na_posicao(self):
        l = self.nova(range(5))
        self.assertEqual(l.remove_na_posicao(2), 2)
        self.assertEqual(l.recupera_da_posicao(0), 0)
        self.assertEqual(l.remove_na_posicao(len(l) - 1), 4)
        self.assertEqual(list(l), [1, 3])
        for i in (-1, 2, 9):
            with self.assertRaises(PosicaoInvalidaError):
                l.remove_na_posicao(i)
        self.ok(l)

    def test_remove_chave(self):
        l = self.nova([5, 6, 7, 6])
        self.assertEqual(l.remove_chave(6), 6)                 # só a primeira
        self.assertEqual(list(l), [5, 7, 6])
        self.assertEqual(l.recupera_chave(5), 5)
        with self.assertRaises(ChaveNaoEncontradaError):
            l.remove_chave(99)
        self.assertIsNone(l.remove_chave(99, se_ausente="ignora"))
        self.assertEqual(list(l), [7, 6])
        with self.assertRaises(ValueError):
            l.remove_chave(7, se_ausente="fim")
        self.ok(l)

    def test_remocao_solta_ponteiros_do_no(self):
        l = self.nova([1, 2, 3])
        no = l._no_posicao(1)
        l.remove_na_posicao(1)
        self.assertIsNone(no.prox)
        if hasattr(no, "ant"):
            self.assertIsNone(no.ant)

    # --- consulta ----------------------------------------------------------------
    def test_consultas_por_posicao(self):
        l = self.nova("abcde")
        self.assertEqual(l.consulta_inicio(), "a")
        self.assertEqual(l.consulta_fim(), "e")
        self.assertEqual(l.consulta_posicao(2), "c")
        self.assertEqual(len(l), 5)                            # não remove
        for i in (-1, 5):
            with self.assertRaises(PosicaoInvalidaError):
                l.consulta_posicao(i)

    def test_consulta_chave(self):
        l = self.nova([Pessoa(1, "a"), Pessoa(2, "b"), Pessoa(2, "c")])
        self.assertEqual(l.consulta_chave(2).nome, "b")        # a primeira
        self.assertEqual(len(l), 3)
        with self.assertRaises(ChaveNaoEncontradaError):
            l.consulta_chave(99)
        self.assertIsNone(l.consulta_chave(99, se_ausente="none"))
        self.assertEqual(l.indice_da_chave(2), 1)
        self.assertEqual(l.indice_da_chave(2, 2), 2)
        self.assertIsNone(l.indice_da_chave(99))

    def test_consulta_proxima(self):
        l = self.nova([Pessoa(1, "a"), Pessoa(2, "b"), Pessoa(1, "c"),
                       Pessoa(3, "d"), Pessoa(1, "e")])
        self.assertEqual(l.consulta_chave(1).nome, "a")
        self.assertEqual(l.consulta_proxima(1).nome, "c")
        self.assertEqual(l.consulta_proxima(1).nome, "e")
        with self.assertRaises(ChaveNaoEncontradaError):       # esgotou
            l.consulta_proxima(1)
        self.assertEqual(l.consulta_proxima(1).nome, "a")      # cursor reiniciou
        self.assertIsNone(l.consulta_proxima(99, se_ausente="none"))

    def test_consulta_proxima_sem_consulta_previa_e_apos_modificacao(self):
        l = self.nova([Pessoa(1, "a"), Pessoa(1, "b")])
        self.assertEqual(l.consulta_proxima(1).nome, "a")      # sem prévia: começa do início
        self.assertEqual(l.consulta_proxima(1).nome, "b")
        l.consulta_chave(1)
        l.insere_no_inicio(Pessoa(7, "x"))                      # modifica → cursor inválido
        self.assertEqual(l.consulta_proxima(1).nome, "a")

    def test_ocorrencias_iterador(self):
        l = self.nova([Pessoa(1, "a"), Pessoa(2, "b"), Pessoa(1, "c")])
        self.assertEqual([p.nome for p in l.ocorrencias(1)], ["a", "c"])
        self.assertEqual(list(l.ocorrencias(9)), [])

    def test_chave_personalizada(self):
        l = self.nova([("x", 1), ("y", 2)], chave=lambda t: t[0])
        self.assertEqual(l.consulta_chave("y"), ("y", 2))
        self.assertIn("x", l)

    # --- interface de sequência --------------------------------------------------
    def test_indexacao_iteracao_contem(self):
        l = self.nova([10, 20, 30])
        self.assertEqual(l[1], 20)
        l[1] = 25
        del l[0]
        self.assertEqual(list(l), [25, 30])
        self.assertEqual(list(reversed(l)), [30, 25])
        self.assertIn(30, l)
        self.assertNotIn(10, l)
        self.assertIn(type(l).__name__, repr(l))
        with self.assertRaises(PosicaoInvalidaError):
            l[2]
        with self.assertRaises(PosicaoInvalidaError):
            l[-1] = 0
        self.ok(l)

    def test_for_e_enumerate(self):
        self.assertEqual([(i, x) for i, x in enumerate(self.nova("ab"))],
                         [(0, "a"), (1, "b")])

    def test_copia_e_limpa(self):
        l = self.nova([1, 2, 3], capacidade=5)
        c = l.copia()
        c.insere_no_fim(4)
        self.assertEqual(list(l), [1, 2, 3])
        self.assertEqual(c.capacidade, 5)
        l.limpa()
        self.assertTrue(l.esta_vazia())
        self.ok(l); self.ok(c)

    # --- troca e ordenação -----------------------------------------------------
    def test_troca(self):
        l = self.nova([1, 2, 3, 4])
        l.troca(0); l.troca(2)
        self.assertEqual(list(l), [2, 1, 4, 3])
        l.troca(1)
        self.assertEqual(list(l), [2, 4, 1, 3])
        for i in (-1, 3, 4):
            with self.assertRaises(PosicaoInvalidaError):
                l.troca(i)
        with self.assertRaises(PosicaoInvalidaError):
            self.nova([1]).troca(0)
        self.ok(l)

    def test_ordena(self):
        rng = random.Random(7)
        for n in (0, 1, 2, 3, 10, 60):
            dados = [rng.randint(0, 20) for _ in range(n)]
            l = self.nova(dados)
            l.ordena()
            self.assertEqual(list(l), sorted(dados))
            self.assertTrue(l.esta_ordenada())
            self.ok(l)
            l.ordena(reverso=True)
            self.assertEqual(list(l), sorted(dados, reverse=True))
            self.assertTrue(l.esta_ordenada(reverso=True))

    def test_ordena_e_estavel_e_aceita_chave(self):
        itens = [Pessoa(2, "a", 30), Pessoa(1, "b", 25), Pessoa(2, "c", 20), Pessoa(1, "d", 25)]
        l = self.nova(itens)
        l.ordena()                                  # por chave (padrão)
        self.assertEqual([p.nome for p in l], ["b", "d", "a", "c"])   # estável
        l.ordena(chave=lambda p: p.idade)
        self.assertEqual([p.idade for p in l], [20, 25, 25, 30])
        self.assertEqual([p.nome for p in l][1:3], ["b", "d"])
        self.assertFalse(l.esta_ordenada())          # por chave, não está
        self.assertTrue(l.esta_ordenada(chave=lambda p: p.idade))

    # --- teste de modelo (fuzz) contra list do Python -----------------------------
    def test_modelo_aleatorio(self):
        rng = random.Random(2026)
        l, modelo = self.nova(), []
        for passo in range(1500):
            op = rng.choice(["ini", "fim", "pos", "rini", "rfim", "rpos", "atu",
                             "troca", "sep", "ord", "chave"])
            n = len(modelo)
            v = rng.randint(0, 30)
            if op == "ini":
                l.insere_no_inicio(v); modelo.insert(0, v)
            elif op == "fim":
                l.insere_no_fim(v); modelo.append(v)
            elif op == "pos":
                i = rng.randint(0, n); l.insere_na_posicao(i, v); modelo.insert(i, v)
            elif op == "rini" and n:
                self.assertEqual(l.remove_do_inicio(), modelo.pop(0))
            elif op == "rfim" and n:
                self.assertEqual(l.remove_do_fim(), modelo.pop())
            elif op == "rpos" and n:
                i = rng.randrange(n); self.assertEqual(l.remove_na_posicao(i), modelo.pop(i))
            elif op == "atu" and n:
                i = rng.randrange(n); l[i] = v; modelo[i] = v
            elif op == "troca" and n > 1:
                i = rng.randrange(n - 1); l.troca(i)
                modelo[i], modelo[i + 1] = modelo[i + 1], modelo[i]
            elif op == "sep":
                i = rng.randint(0, n)
                resto = l.separa_na_posicao(i)
                self.ok(resto)
                self.assertEqual(list(resto), modelo[i:])
                l.concatena(resto)
            elif op == "ord":
                l.ordena(); modelo.sort()
            elif op == "chave":
                self.assertEqual(l.indice_da_chave(v), modelo.index(v) if v in modelo else None)
            self.assertEqual(list(l), modelo)
            self.ok(l)


class ContratoListaEncadeada:
    """Operações exclusivas de listas encadeadas (concatenar, separar, inserir lista)."""

    def test_concatena(self):
        a, b = self.nova([1, 2]), self.nova([3, 4])
        r = a.concatena(b)
        self.assertIs(r, a)
        self.assertEqual(list(a), [1, 2, 3, 4])
        self.assertTrue(b.esta_vazia())                         # nós foram movidos
        a.insere_no_fim(5)
        self.assertEqual(list(a), [1, 2, 3, 4, 5])
        self.ok(a); self.ok(b)

    def test_concatena_casos_de_borda(self):
        vazia = self.nova()
        a = self.nova([1])
        a.concatena(vazia)
        self.assertEqual(list(a), [1])
        vazia.concatena(self.nova([7, 8]))
        self.assertEqual(list(vazia), [7, 8])
        self.ok(vazia)
        a.concatena(a)                                          # consigo mesma (cópia)
        self.assertEqual(list(a), [1, 1])
        self.ok(a)

    def test_concatena_com_copia_e_com_outro_tipo(self):
        a, b = self.nova([1]), self.nova([2])
        a.concatena(b, copiar=True)
        self.assertEqual(list(b), [2])
        c = ListaEncadeadaSimples([3]) if self.classe is not ListaEncadeadaSimples \
            else ListaEncadeadaDupla([3])
        a.concatena(c)                                          # tipo diferente: copia
        self.assertEqual(list(a), [1, 2, 3])
        self.assertEqual(list(c), [3])
        with self.assertRaises(TypeError):
            a.concatena(42)
        self.ok(a)

    def test_concatena_overflow(self):
        a = self.nova([1, 2], capacidade=3)
        with self.assertRaises(EstruturaCheiaError):
            a.concatena(self.nova([3, 4]))
        self.assertEqual(list(a), [1, 2])

    def test_separa_na_posicao(self):
        for i in range(0, 6):
            l = self.nova(range(5))
            resto = l.separa_na_posicao(i)
            self.assertEqual(list(l), list(range(i)))
            self.assertEqual(list(resto), list(range(i, 5)))
            self.ok(l); self.ok(resto)
            l.insere_no_fim("x"); resto.insere_no_inicio("y")
            self.ok(l); self.ok(resto)
        l = self.nova([1, 2])
        for i in (-1, 3):
            with self.assertRaises(PosicaoInvalidaError):
                l.separa_na_posicao(i)

    def test_separa_na_chave(self):
        l = self.nova([1, 2, 3, 2, 4])
        resto = l.separa_na_chave(2)
        self.assertEqual(list(l), [1])
        self.assertEqual(list(resto), [2, 3, 2, 4])
        with self.assertRaises(ChaveNaoEncontradaError):
            l.separa_na_chave(99)

    def test_insere_lista_entre_nos(self):
        l2 = self.nova([1, 2, 5])
        l1 = self.nova([3, 4])
        l2.insere_lista_na_posicao(l1, 2)
        self.assertEqual(list(l2), [1, 2, 3, 4, 5])
        self.assertTrue(l1.esta_vazia())
        self.ok(l2)
        for i, esperado in ((0, [9, 8, 1, 2, 3, 4, 5]), (5, [1, 2, 3, 4, 5, 9, 8])):
            x = self.nova([1, 2, 3, 4, 5])
            x.insere_lista_na_posicao(self.nova([9, 8]), i)
            self.assertEqual(list(x), esperado)
            self.ok(x)
        with self.assertRaises(PosicaoInvalidaError):
            l2.insere_lista_na_posicao(self.nova([0]), 99)
        l2.insere_lista_na_posicao(self.nova(), 1)              # lista vazia: nada muda
        self.assertEqual(len(l2), 5)

    def test_insere_lista_por_chave(self):
        l = self.nova([1, 2, 3])
        l.insere_lista_depois_da_chave(self.nova([20, 21]), 2)
        l.insere_lista_antes_da_chave(self.nova([0]), 1)
        self.assertEqual(list(l), [0, 1, 2, 20, 21, 3])
        with self.assertRaises(ChaveNaoEncontradaError):
            l.insere_lista_antes_da_chave(self.nova([9]), 99)
        self.ok(l)


def _gera(nome, classe, listas=True):
    bases = (ContratoLinear, ContratoListaEncadeada, unittest.TestCase) if listas \
        else (ContratoLinear, unittest.TestCase)
    return type(nome, bases, {"classe": classe})


TesteListaEncadeadaSimples = _gera("TesteListaEncadeadaSimples", ListaEncadeadaSimples)
TesteListaEncadeadaDupla = _gera("TesteListaEncadeadaDupla", ListaEncadeadaDupla)
TesteListaCircularDupla = _gera("TesteListaCircularDupla", ListaCircularDupla)
TesteFila = _gera("TesteFila", Fila)
TesteDeque = _gera("TesteDeque", Deque)


class TesteEspecificos(unittest.TestCase):
    def test_circular_fecha_o_anel(self):
        c = ListaCircularDupla([1, 2, 3])
        self.assertIs(c._fim.prox, c._inicio)
        self.assertIs(c._inicio.ant, c._fim)
        self.assertEqual(c.no_seguinte(2), 1)
        self.assertEqual(c.no_seguinte(0), 2)
        c.remove_do_inicio(); c.remove_do_fim()
        self.assertIs(c._inicio.prox, c._inicio)                 # único nó aponta para si
        confere_invariantes(self, c)

    def test_concatena_circular_em_dupla_nao_corrompe_nenhuma_das_duas(self):
        """Regressão: Dupla e Circular compartilham a classe de nó; mover nós de
        uma circular para uma dupla deixava o anel preso dentro da dupla."""
        d, c = ListaEncadeadaDupla([1]), ListaCircularDupla([2, 3])
        d.concatena(c)
        self.assertEqual(list(d), [1, 2, 3])
        self.assertEqual(list(c), [2, 3])                        # a circular permanece intacta
        confere_invariantes(self, d)
        confere_invariantes(self, c)
        d.insere_no_fim(4)                                       # fim da dupla continua nulo
        self.assertEqual(list(d), [1, 2, 3, 4])

    def test_dupla_acessa_pelo_lado_mais_proximo(self):
        l = ListaEncadeadaDupla(range(100))
        self.assertEqual(l[99], 99)
        self.assertEqual(l[60], 60)
        self.assertEqual(l[40], 40)

    def test_hierarquia(self):
        from estruturas import EstruturaLinear, ListaEncadeada
        for c in (ListaEncadeadaSimples, ListaEncadeadaDupla, Fila, Deque, ListaCircularDupla):
            self.assertTrue(issubclass(c, EstruturaLinear))
            self.assertTrue(issubclass(c, ListaEncadeada))
        with self.assertRaises(TypeError):
            EstruturaLinear()                                    # classe abstrata

    def test_fila_fifo(self):
        f = Fila()
        for x in "abc":
            f.enfileira(x)
        self.assertEqual((f.frente(), f.tras()), ("a", "c"))
        self.assertEqual([f.desenfileira() for _ in range(3)], ["a", "b", "c"])
        with self.assertRaises(EstruturaVaziaError):
            f.desenfileira()
        g = Fila(capacidade=1)
        g.enfileira(1)
        with self.assertRaises(EstruturaCheiaError):
            g.enfileira(2)

    def test_deque_quatro_extremidades(self):
        d = Deque()
        d.insere_tras(2); d.insere_frente(1); d.insere_tras(3); d.insere_frente(0)
        self.assertEqual(list(d), [0, 1, 2, 3])
        self.assertEqual((d.frente(), d.tras()), (0, 3))
        self.assertEqual((d.remove_frente(), d.remove_tras()), (0, 3))
        self.assertEqual(list(d), [1, 2])
        d.remove_frente(); d.remove_tras()
        with self.assertRaises(EstruturaVaziaError):
            d.remove_tras()

    def test_lista_longa_nao_estoura_a_pilha(self):
        l = ListaEncadeadaSimples(range(50000))
        self.assertEqual(l.consulta_fim(), 49999)
        del l


if __name__ == "__main__":
    unittest.main()
