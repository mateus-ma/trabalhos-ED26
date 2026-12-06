import pytest
from estruturas.estrutura_linear import EstruturaLinear


class EstruturaTeste(EstruturaLinear):
    """Implementação auxiliar exclusivamente para testar a classe abstrata."""
    def __init__(self, dados=(), **kwargs):
        super().__init__(**kwargs)
        self.dados = []
        self.carregar(dados)

    def inserir(self, i, dado):
        self._validar_indice(i, True)
        self._validar_capacidade()
        self.dados.insert(i, dado)
        self._tamanho += 1
        self._invalidar_busca()

    def remover(self, i):
        self._validar_indice(i)
        dado = self.dados.pop(i)
        self._tamanho -= 1
        self._invalidar_busca()
        return dado

    def consultar(self, i):
        self._validar_indice(i)
        return self.dados[i]

    def atualizar(self, i, dado):
        self._validar_indice(i)
        self.dados[i] = dado
        self._invalidar_busca()

    def __iter__(self):
        return iter(self.dados)


def test_abstrata():
    with pytest.raises(TypeError):
        EstruturaLinear()


def test_capacidade():
    e = EstruturaTeste(capacidade=1)
    assert e.esta_vazia()
    e.inserir_fim(1)
    assert e.esta_cheia() and len(e) == 1
    with pytest.raises(OverflowError):
        e.inserir_inicio(2)


def test_operacoes():
    e = EstruturaTeste([2, 4])
    e.inserir_antes(4, 3)
    e.inserir_depois(4, 5)
    e.inserir_inicio(1)
    e.atualizar_chave(3, 9)
    assert e.remover_chave(9) == 9
    assert e.remover_inicio() == 1
    assert e.remover_fim() == 5
    assert list(e) == [2, 4]
    assert e.consultar_inicio() == 2 and e.consultar_fim() == 4


def test_busca():
    e = EstruturaTeste([(1,'a'), (2,'b'), (1,'c')], chave=lambda x:x[0])
    assert e.buscar(1) == (1,'a')
    assert e.buscar_proximo(1) == (1,'c')
    with pytest.raises(KeyError):
        e.buscar_proximo(1)


def test_ordenacao():
    e = EstruturaTeste([4, 1, 3, 1])
    e.ordenar()
    assert list(e) == [1, 1, 3, 4]


def test_erros():
    e = EstruturaTeste()
    with pytest.raises(IndexError):
        e.remover_inicio()
    with pytest.raises(KeyError):
        e.buscar(10)
    with pytest.raises(IndexError):
        e.inserir(1, 10)
