from dataclasses import dataclass
from .estrutura_linear import EstruturaLinear, T

@dataclass(eq=False)
class NoDuplo:
    dado: object
    anterior: 'NoDuplo | None' = None
    proximo: 'NoDuplo | None' = None

class ListaDupla(EstruturaLinear[T]):
    def __init__(self, dados=(), capacidade=None, chave=None, circular=False):
        super().__init__(capacidade, chave)
        self._inicio = self._fim = None
        self.circular = circular
        self.carregar(dados)

    def _no(self, i):
        self._validar_indice(i)
        if i == 0: return self._inicio
        if i == len(self)-1: return self._fim
        if i <= (len(self)-1)//2:
            n = self._inicio
            for _ in range(i): n = n.proximo
        else:
            n = self._fim
            for _ in range(len(self)-1-i): n = n.anterior
        return n

    def __iter__(self):
        n = self._inicio
        for _ in range(len(self)):
            yield n.dado
            n = n.proximo

    def __reversed__(self):
        n = self._fim
        for _ in range(len(self)):
            yield n.dado
            n = n.anterior

    def _extremos(self):
        if self._inicio is not None:
            self._inicio.anterior = self._fim if self.circular else None
            self._fim.proximo = self._inicio if self.circular else None

    def inserir(self, i, dado):
        self._validar_indice(i, True)
        self._validar_capacidade()
        a = None if i == 0 else (self._fim if i == len(self) else self._no(i-1))
        b = None if i == len(self) else (self._inicio if i == 0 else self._no(i))
        n = NoDuplo(dado, a, b)
        if a: a.proximo = n
        else: self._inicio = n
        if b: b.anterior = n
        else: self._fim = n
        self._tamanho += 1
        self._extremos()
        self._invalidar_busca()

    def remover(self, i):
        n = self._no(i)
        a = n.anterior if i else None
        b = n.proximo if i < len(self)-1 else None
        if a: a.proximo = b
        else: self._inicio = b
        if b: b.anterior = a
        else: self._fim = a
        self._tamanho -= 1
        self._extremos()
        n.anterior = n.proximo = None
        self._invalidar_busca()
        return n.dado

    def consultar(self, i): return self._no(i).dado
    def atualizar(self, i, dado):
        self._no(i).dado = dado
        self._invalidar_busca()

    def _swap_nos(self, a, b):
        a.dado, b.dado = b.dado, a.dado
        self._invalidar_busca()

    def swap(self, i):
        self._validar_indice(i+1)
        a = self._no(i)
        self._swap_nos(a, a.proximo)

    def ordenar(self):
        for limite in range(len(self)-1, 0, -1):
            n = self._inicio
            trocou = False
            for _ in range(limite):
                b = n.proximo
                if self._chave(n.dado) > self._chave(b.dado):
                    self._swap_nos(n,b)
                    trocou = True
                n = b
            if not trocou: break
