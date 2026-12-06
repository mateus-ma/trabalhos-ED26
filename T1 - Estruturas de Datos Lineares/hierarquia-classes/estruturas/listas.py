"""Listas encadeadas: simples, dupla e circular dupla.

Hierarquia::

    EstruturaLinear (abstrata, base.py)
      └── ListaEncadeada (abstrata: mecânica comum de nós)
            ├── ListaEncadeadaSimples
            └── ListaEncadeadaDupla
                  └── ListaCircularDupla

Toda ligação/desligação de nós passa por ``_encadeia_entre`` e
``_desencadeia``, que dependem apenas de ``_liga`` (única diferença real entre
lista simples e dupla). Assim, inserção, remoção, concatenação, separação e
inserção de lista dentro de lista compartilham o mesmo código.

Os percursos usam a *contagem* de nós (``_tamanho``) e não ``prox is None``,
o que permite à lista circular reutilizar tudo sem laço infinito.
"""
from abc import abstractmethod
from typing import Any, Iterator, Tuple

from .base import EstruturaLinear
from .excecoes import ChaveNaoEncontradaError


class NoDaLista:
    """Nó da lista encadeada simples."""
    __slots__ = ("dado", "prox")

    def __init__(self, dado: Any) -> None:
        self.dado = dado
        self.prox = None

    def __repr__(self) -> str:
        return f"NoDaLista({self.dado!r})"


class NoDaListaDupla(NoDaLista):
    """Nó da lista duplamente encadeada (acrescenta ``ant``)."""
    __slots__ = ("ant",)

    def __init__(self, dado: Any) -> None:
        super().__init__(dado)
        self.ant = None


class ListaEncadeada(EstruturaLinear):
    """Mecânica comum às listas encadeadas (ponteiros ``_inicio`` e ``_fim``)."""

    _classe_no = NoDaLista

    # -- ganchos específicos de cada tipo de lista ----------------------
    @abstractmethod
    def _liga(self, a, b) -> None:
        """Faz ``a`` apontar para ``b``; tolera ``a`` ou ``b`` None."""

    @abstractmethod
    def _isola(self, no) -> None:
        """Zera os ponteiros do nó removido (ajuda o coletor de lixo)."""

    @abstractmethod
    def _ant_e_no(self, i: int) -> Tuple[Any, Any]:
        """Devolve (nó anterior ou None, nó da posição i)."""

    def _pos_modificacao(self) -> None:
        """Gancho chamado após qualquer religação (circular fecha o anel)."""

    # -- armazenamento ---------------------------------------------------
    def _inicializa_armazenamento(self) -> None:
        self._inicio = None
        self._fim = None

    def _primeiro_no(self):
        return self._inicio

    def _nos(self) -> Iterator:
        no = self._inicio
        for _ in range(self._tamanho):
            yield no
            no = no.prox

    def _no_posicao(self, i: int):
        if i == 0:
            return self._inicio
        if i == self._tamanho - 1:
            return self._fim
        no = self._inicio
        for _ in range(i):
            no = no.prox
        return no

    # -- religação genérica ---------------------------------------------
    def _encadeia_entre(self, ant, primeiro, ultimo, post) -> None:
        """Liga a cadeia ``primeiro..ultimo`` entre ``ant`` e ``post``.

        ``ant``/``post`` None significam início/fim da lista. Serve para um
        nó único (``primeiro is ultimo``) ou para uma lista inteira.
        """
        self._liga(ant, primeiro)
        self._liga(ultimo, post)
        if ant is None:
            self._inicio = primeiro
        if post is None:
            self._fim = ultimo
        self._pos_modificacao()

    def _desencadeia(self, ant, no, post) -> None:
        self._liga(ant, post)
        if ant is None:
            self._inicio = post
        if post is None:
            self._fim = ant
        self._isola(no)
        self._pos_modificacao()

    def _ant_e_post_da_insercao(self, i: int):
        if i == 0:
            return None, self._inicio
        if i == self._tamanho:
            return self._fim, None
        ant = self._no_posicao(i - 1)
        return ant, ant.prox

    def _insere_posicao(self, i: int, dado: Any) -> None:
        novo = self._classe_no(dado)
        ant, post = self._ant_e_post_da_insercao(i)
        self._encadeia_entre(ant, novo, novo, post)

    def _remove_posicao(self, i: int) -> Any:
        ant, no = self._ant_e_no(i)
        post = None if i == self._tamanho - 1 else no.prox
        self._desencadeia(ant, no, post)
        return no.dado

    # ------------------------------------------------------------------
    # Operações extras do enunciado (listas encadeadas)
    # ------------------------------------------------------------------
    def _prepara_outra(self, outra, copiar: bool) -> "ListaEncadeada":
        """Devolve uma lista compatível cujos nós podem ser absorvidos."""
        if not isinstance(outra, EstruturaLinear):
            raise TypeError("esperava uma estrutura linear")
        # Só se movem nós entre listas da MESMA classe; qualquer outra
        # estrutura é copiada (a original permanece intacta).
        if copiar or outra is self or type(outra) is not type(self):
            return type(self)(list(outra), chave=self._chave)
        return outra

    @staticmethod
    def _esvazia_sem_desligar(outra: "ListaEncadeada") -> None:
        outra._inicio = outra._fim = None
        outra._tamanho = 0
        outra._modificou()

    def concatena(self, outra, *, copiar: bool = False) -> "ListaEncadeada":
        """Encadeia o fim desta lista no início de ``outra`` em O(1).

        Por padrão os nós de ``outra`` são *movidos* para ``self`` e ``outra``
        fica vazia. Com ``copiar=True`` (ou se ``outra is self`` ou se ``outra``
        não for exatamente da mesma classe) ``outra`` permanece intacta.
        Devolve ``self``.
        """
        outra = self._prepara_outra(outra, copiar)
        if outra.esta_vazia():
            return self
        self._verifica_capacidade(outra._tamanho)
        self._encadeia_entre(self._fim, outra._inicio, outra._fim, None)
        self._tamanho += outra._tamanho
        self._esvazia_sem_desligar(outra)
        self._modificou()
        return self

    def separa_na_posicao(self, i: int) -> "ListaEncadeada":
        """Corta a lista na posição ``i`` (0..n).

        ``self`` fica com ``[0, i)`` e a lista devolvida com ``[i, n)``.
        """
        self._valida_posicao(i, inclui_fim=True)
        nova = type(self)(chave=self._chave, capacidade=self._capacidade)
        n = self._tamanho
        if i == n:
            return nova
        if i == 0:
            ant, no = None, self._inicio
        else:
            ant = self._no_posicao(i - 1)
            no = ant.prox
        ultimo = self._fim
        self._liga(ant, None)      # ant.prox = None
        self._liga(None, no)       # no.ant = None (lista dupla)
        nova._inicio, nova._fim, nova._tamanho = no, ultimo, n - i
        self._fim = ant
        if ant is None:
            self._inicio = None
        self._tamanho = i
        self._pos_modificacao()
        nova._pos_modificacao()
        self._modificou()
        nova._modificou()
        return nova

    def separa_na_chave(self, k: Any) -> "ListaEncadeada":
        """Corta antes do primeiro item de chave ``k`` (ele inicia a 2ª lista)."""
        i = self.indice_da_chave(k)
        if i is None:
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        return self.separa_na_posicao(i)

    def insere_lista_na_posicao(self, outra, i: int, *, copiar: bool = False):
        """Insere a lista ``outra`` (L1) entre os nós ``i-1`` e ``i`` de ``self`` (L2).

        Após a operação o primeiro item de ``outra`` ocupa a posição ``i``.
        Mesma semântica de movimentação/cópia de :meth:`concatena`.
        """
        self._valida_posicao(i, inclui_fim=True)
        outra = self._prepara_outra(outra, copiar)
        if outra.esta_vazia():
            return self
        self._verifica_capacidade(outra._tamanho)
        ant, post = self._ant_e_post_da_insercao(i)
        self._encadeia_entre(ant, outra._inicio, outra._fim, post)
        self._tamanho += outra._tamanho
        self._esvazia_sem_desligar(outra)
        self._modificou()
        return self

    def insere_lista_antes_da_chave(self, outra, k: Any, *, copiar: bool = False):
        i = self.indice_da_chave(k)
        if i is None:
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        return self.insere_lista_na_posicao(outra, i, copiar=copiar)

    def insere_lista_depois_da_chave(self, outra, k: Any, *, copiar: bool = False):
        i = self.indice_da_chave(k)
        if i is None:
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        return self.insere_lista_na_posicao(outra, i + 1, copiar=copiar)


class ListaEncadeadaSimples(ListaEncadeada):
    """Lista simplesmente encadeada com ponteiros de início e fim."""

    _classe_no = NoDaLista

    def _liga(self, a, b) -> None:
        if a is not None:
            a.prox = b

    def _isola(self, no) -> None:
        no.prox = None

    def _ant_e_no(self, i: int):
        if i == 0:
            return None, self._inicio
        ant = self._no_posicao(i - 1)
        return ant, ant.prox


class ListaEncadeadaDupla(ListaEncadeada):
    """Lista duplamente encadeada: acessos pelo fim e remoções no fim em O(1)."""

    _classe_no = NoDaListaDupla

    def _liga(self, a, b) -> None:
        if a is not None:
            a.prox = b
        if b is not None:
            b.ant = a

    def _isola(self, no) -> None:
        no.prox = None
        no.ant = None

    def _no_posicao(self, i: int):
        """Percorre a partir da extremidade mais próxima."""
        n = self._tamanho
        if i < n / 2:
            no = self._inicio
            for _ in range(i):
                no = no.prox
        else:
            no = self._fim
            for _ in range(n - 1 - i):
                no = no.ant
        return no

    def _ant_e_no(self, i: int):
        no = self._no_posicao(i)
        return (None if i == 0 else no.ant), no

    def __reversed__(self) -> Iterator[Any]:
        no = self._fim
        for _ in range(self._tamanho):
            yield no.dado
            no = no.ant


class ListaCircularDupla(ListaEncadeadaDupla):
    """Lista duplamente encadeada *circular*: ``fim.prox`` é o início e
    ``inicio.ant`` é o fim. Usada pelo editor para figuras fechadas."""

    def _pos_modificacao(self) -> None:
        if self._inicio is not None:
            self._fim.prox = self._inicio
            self._inicio.ant = self._fim

    def no_seguinte(self, i: int):
        """Dado da posição seguinte a ``i`` com volta circular (n→0)."""
        self._valida_posicao(i)
        return self._no_posicao(i).prox.dado
