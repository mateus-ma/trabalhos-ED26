"""Contrato e operações comuns das estruturas lineares."""
from abc import ABC, abstractmethod
from typing import Generic, TypeVar, Callable, Iterable, Iterator, Any

T = TypeVar('T')


class EstruturaLinear(ABC, Generic[T]):
    def __init__(self, capacidade: int | None = None,
                 chave: Callable[[T], Any] | None = None):
        if capacidade is not None and not isinstance(capacidade, int):
            raise TypeError("Capacidade deve ser inteira")
        if capacidade is not None and capacidade < 0:
            raise ValueError('Capacidade negativa')
        self._tamanho = 0
        self._capacidade = capacidade
        self._chave = chave if chave is not None else lambda dado: dado
        self._busca = None

    def tamanho(self) -> int:
        return self._tamanho

    def __len__(self) -> int:
        return self.tamanho()

    def esta_vazia(self) -> bool:
        return len(self) == 0

    def esta_cheia(self) -> bool:
        return self._capacidade is not None and len(self) >= self._capacidade

    def _validar_indice(self, i: int, insercao: bool = False):
        if not isinstance(i, int):
            raise TypeError("Índice deve ser inteiro")
        limite = len(self) + int(insercao)
        if not 0 <= i < limite:
            raise IndexError('Posição inválida')

    def _validar_capacidade(self):
        if self.esta_cheia():
            raise OverflowError('Estrutura cheia')

    def _invalidar_busca(self):
        self._busca = None

    # Subclasses devem manter tamanho, capacidade e invalidar buscas após mutações.
    @abstractmethod
    def inserir(self, i: int, dado: T) -> None: ...

    @abstractmethod
    def remover(self, i: int) -> T: ...

    @abstractmethod
    def consultar(self, i: int) -> T: ...

    @abstractmethod
    def atualizar(self, i: int, dado: T) -> None: ...

    @abstractmethod
    def __iter__(self) -> Iterator[T]: ...

    def __getitem__(self, i: int) -> T:
        return self.consultar(i)

    def __setitem__(self, i: int, dado: T):
        self.atualizar(i, dado)

    def carregar(self, dados: Iterable[T]):
        for dado in dados:
            self.inserir_fim(dado)

    def inserir_inicio(self, dado: T):
        self.inserir(0, dado)

    def inserir_fim(self, dado: T):
        self.inserir(len(self), dado)

    def remover_inicio(self) -> T:
        return self.remover(0)

    def remover_fim(self) -> T:
        return self.remover(len(self) - 1)

    def consultar_inicio(self) -> T:
        return self.consultar(0)

    def consultar_fim(self) -> T:
        return self.consultar(len(self) - 1)

    def _indice_chave(self, chave: Any) -> int:
        for i, dado in enumerate(self):
            if self._chave(dado) == chave:
                return i
        raise KeyError(chave)

    def inserir_antes(self, chave: Any, dado: T):
        self.inserir(self._indice_chave(chave), dado)

    def inserir_depois(self, chave: Any, dado: T):
        self.inserir(self._indice_chave(chave) + 1, dado)

    def atualizar_chave(self, chave: Any, dado: T):
        self.atualizar(self._indice_chave(chave), dado)

    def remover_chave(self, chave: Any) -> T:
        return self.remover(self._indice_chave(chave))

    def buscar(self, chave: Any) -> T:
        self._invalidar_busca()
        self._busca = (chave, iter(self))
        return self.buscar_proximo(chave)

    def buscar_proximo(self, chave: Any) -> T:
        if self._busca is None or self._busca[0] != chave:
            raise KeyError(chave)
        for dado in self._busca[1]:
            if self._chave(dado) == chave:
                return dado
        self._invalidar_busca()
        raise KeyError(chave)

    def swap(self, i: int):
        self._validar_indice(i)
        self._validar_indice(i + 1)
        a, b = self.consultar(i), self.consultar(i + 1)
        self.atualizar(i, b)
        self.atualizar(i + 1, a)

    def ordenar(self):
        # Bubble Sort inicial; acesso indexado pode ser caro em listas encadeadas.
        for fim in range(len(self) - 1, 0, -1):
            trocou = False
            for i in range(fim):
                if self._chave(self.consultar(i)) > self._chave(self.consultar(i + 1)):
                    self.swap(i)
                    trocou = True
            if not trocou:
                break
