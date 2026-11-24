"""Classe abstrata raiz da hierarquia de estruturas de dados lineares.

``EstruturaLinear`` generaliza tudo que é comum às listas encadeadas, filas e
deques (padrão *Template Method*): validação de posições, controle de
overflow/underflow, operações por chave, cursor de ``consulta_proxima``,
``troca`` de posições sucessivas e ordenação por bolha.

As subclasses só precisam implementar as primitivas de armazenamento,
identificadas pelo prefixo ``_`` e decoradas com ``@abstractmethod``.

Convenções
----------
* Posições são **0-based**, como em Python (o notebook-base do professor usa
  posições 1-based em ``insereNaPosicao``; ver relatório, "Inconsistências").
* Posições negativas **não** são aceitas: lançam ``PosicaoInvalidaError``.
* "Chave" de um item: por padrão ``item.chave`` se existir; caso contrário o
  próprio item. Pode-se passar ``chave=callable`` ao construtor.
* ``se_ausente`` seleciona o comportamento pedido no enunciado quando a chave
  não existe: ``"erro"`` (exceção), ``"fim"`` (inserir no fim), ``"ignora"``
  (não fazer nada) ou ``"none"`` (devolver ``None``).
"""
from abc import ABC, abstractmethod
from itertools import islice
from typing import Any, Callable, Iterable, Iterator, Optional

from .excecoes import (ChaveNaoEncontradaError, EstruturaCheiaError,
                       EstruturaVaziaError, PosicaoInvalidaError)


def chave_padrao(dado: Any) -> Any:
    """Chave de um item: ``dado.chave`` se existir, senão o próprio dado."""
    return getattr(dado, "chave", dado)


class EstruturaLinear(ABC):
    """Estrutura linear abstrata (lista, fila, deque...)."""

    def __init__(self, iteravel: Optional[Iterable] = None, *,
                 capacidade: Optional[int] = None,
                 chave: Optional[Callable[[Any], Any]] = None) -> None:
        if capacidade is not None and capacidade < 0:
            raise ValueError("capacidade não pode ser negativa")
        self._capacidade = capacidade
        self._chave = chave or chave_padrao
        self._tamanho = 0
        self._versao = 0          # incrementa a cada modificação (invalida cursor)
        self._cursor = None       # (chave, posição, versão) da última consulta
        self._inicializa_armazenamento()
        if iteravel is not None:
            self.estende(iteravel)

    # ------------------------------------------------------------------
    # Primitivas que as subclasses implementam (não validam nada)
    # ------------------------------------------------------------------
    @abstractmethod
    def _inicializa_armazenamento(self) -> None:
        """Cria os campos internos (ponteiros) de uma estrutura vazia."""

    @abstractmethod
    def _primeiro_no(self):
        """Primeiro nó (objeto com ``dado`` e ``prox``) ou ``None``."""

    @abstractmethod
    def _nos(self) -> Iterator:
        """Percorre os nós do início ao fim."""

    @abstractmethod
    def _no_posicao(self, i: int):
        """Nó da posição ``i`` (já validada)."""

    @abstractmethod
    def _insere_posicao(self, i: int, dado: Any) -> None:
        """Liga um novo nó de modo que ele fique na posição ``i`` (0..n)."""

    @abstractmethod
    def _remove_posicao(self, i: int) -> Any:
        """Desliga o nó da posição ``i`` (0..n-1) e devolve o seu dado."""

    # ------------------------------------------------------------------
    # Comprimento, underflow, overflow, construção
    # ------------------------------------------------------------------
    @property
    def capacidade(self) -> Optional[int]:
        return self._capacidade

    def comprimento(self) -> int:
        """Quantidade de itens armazenados (length function)."""
        return self._tamanho

    def __len__(self) -> int:
        return self._tamanho

    def esta_vazia(self) -> bool:
        """True se não há itens (condição de *underflow*)."""
        return self._tamanho == 0

    def esta_cheia(self) -> bool:
        """True se a capacidade foi atingida (*overflow*); sem limite → False."""
        return self._capacidade is not None and self._tamanho >= self._capacidade

    @classmethod
    def de_iteravel(cls, iteravel: Iterable, **kwargs) -> "EstruturaLinear":
        """Cria a estrutura a partir de qualquer iterável/iterator do Python."""
        return cls(iteravel, **kwargs)

    def estende(self, iteravel: Iterable) -> None:
        """Insere todos os itens do iterável no fim. Atômica quanto ao overflow."""
        itens = list(iteravel)
        if (self._capacidade is not None
                and self._tamanho + len(itens) > self._capacidade):
            raise EstruturaCheiaError(
                f"{len(itens)} itens não cabem: capacidade {self._capacidade}, "
                f"ocupação {self._tamanho}")
        for item in itens:
            self.insere_no_fim(item)

    def copia(self):
        """Cópia rasa (novos nós, mesmos objetos de dado)."""
        return type(self)(list(self), capacidade=self._capacidade,
                          chave=self._chave)

    def limpa(self) -> None:
        """Remove todos os itens (um a um, para soltar as referências)."""
        while not self.esta_vazia():
            self.remove_do_inicio()

    # ------------------------------------------------------------------
    # Validações internas
    # ------------------------------------------------------------------
    def _modificou(self) -> None:
        self._versao += 1
        self._cursor = None

    def _verifica_capacidade(self, extra: int = 1) -> None:
        if (self._capacidade is not None
                and self._tamanho + extra > self._capacidade):
            raise EstruturaCheiaError(
                f"overflow: capacidade {self._capacidade} excedida")

    def _valida_posicao(self, i: int, *, inclui_fim: bool = False) -> int:
        if not isinstance(i, int) or isinstance(i, bool):
            raise TypeError(f"posição deve ser int, não {type(i).__name__}")
        limite = self._tamanho if inclui_fim else self._tamanho - 1
        if not 0 <= i <= limite:
            raise PosicaoInvalidaError(
                f"posição {i} fora dos limites [0, {limite}] "
                f"(comprimento {self._tamanho})")
        return i

    @staticmethod
    def _valida_modo(modo: str, permitidos: tuple) -> None:
        if modo not in permitidos:
            raise ValueError(f"se_ausente deve ser um de {permitidos}, não {modo!r}")

    def _exige_nao_vazia(self) -> None:
        if self.esta_vazia():
            raise EstruturaVaziaError("underflow: a estrutura está vazia")

    # ------------------------------------------------------------------
    # (4) Inserção
    # ------------------------------------------------------------------
    def insere_no_inicio(self, dado: Any) -> None:
        self._verifica_capacidade()
        self._insere_posicao(0, dado)
        self._tamanho += 1
        self._modificou()

    def insere_no_fim(self, dado: Any) -> None:
        self._verifica_capacidade()
        self._insere_posicao(self._tamanho, dado)
        self._tamanho += 1
        self._modificou()

    def insere_na_posicao(self, i: int, dado: Any) -> None:
        """Insere de modo que ``dado`` passe a ocupar a posição ``i`` (0..n).

        ``PosicaoInvalidaError`` se ``i`` estiver fora de [0, n].
        """
        self._valida_posicao(i, inclui_fim=True)
        self._verifica_capacidade()
        self._insere_posicao(i, dado)
        self._tamanho += 1
        self._modificou()

    def insere_antes_da_chave(self, k: Any, dado: Any, *, se_ausente: str = "erro") -> None:
        """Insere ``dado`` antes do primeiro item de chave ``k``.

        ``se_ausente``: ``"erro"`` → ``ChaveNaoEncontradaError``; ``"fim"`` →
        insere no fim.
        """
        self._insere_em_torno_da_chave(k, dado, 0, se_ausente)

    def insere_depois_da_chave(self, k: Any, dado: Any, *, se_ausente: str = "erro") -> None:
        """Insere ``dado`` depois do primeiro item de chave ``k`` (ver acima)."""
        self._insere_em_torno_da_chave(k, dado, 1, se_ausente)

    def _insere_em_torno_da_chave(self, k, dado, deslocamento, se_ausente) -> None:
        self._valida_modo(se_ausente, ("erro", "fim"))
        i = self.indice_da_chave(k)
        if i is None:
            if se_ausente == "fim":
                self.insere_no_fim(dado)
                return
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        self.insere_na_posicao(i + deslocamento, dado)

    # ------------------------------------------------------------------
    # (5) Atualização
    # ------------------------------------------------------------------
    def atualiza_chave(self, k: Any, novo_dado: Any) -> Any:
        """Substitui o primeiro item de chave ``k``; devolve o item antigo."""
        i = self.indice_da_chave(k)
        if i is None:
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        return self.atualiza_posicao(i, novo_dado)

    def atualiza_posicao(self, i: int, novo_dado: Any) -> Any:
        """Substitui o item da posição ``i``; devolve o item antigo."""
        self._valida_posicao(i)
        no = self._no_posicao(i)
        antigo, no.dado = no.dado, novo_dado
        self._modificou()
        return antigo

    # ------------------------------------------------------------------
    # (6) Remoção (todas devolvem o item removido: "recuperar")
    # ------------------------------------------------------------------
    def remove_do_inicio(self) -> Any:
        self._exige_nao_vazia()
        return self._remove_e_conta(0)

    def remove_do_fim(self) -> Any:
        self._exige_nao_vazia()
        return self._remove_e_conta(self._tamanho - 1)

    def remove_na_posicao(self, i: int) -> Any:
        self._valida_posicao(i)
        return self._remove_e_conta(i)

    def remove_chave(self, k: Any, *, se_ausente: str = "erro") -> Any:
        """Remove o primeiro item de chave ``k`` e o devolve.

        ``se_ausente="erro"`` → exceção; ``"ignora"`` → não faz nada e devolve None.
        """
        self._valida_modo(se_ausente, ("erro", "ignora"))
        i = self.indice_da_chave(k)
        if i is None:
            if se_ausente == "ignora":
                return None
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        return self._remove_e_conta(i)

    def _remove_e_conta(self, i: int) -> Any:
        dado = self._remove_posicao(i)
        self._tamanho -= 1
        self._modificou()
        return dado

    # Nomes do enunciado para o comportamento "recuperar" (remove e devolve)
    def recupera_do_inicio(self) -> Any:
        return self.remove_do_inicio()

    def recupera_do_fim(self) -> Any:
        return self.remove_do_fim()

    def recupera_da_posicao(self, i: int) -> Any:
        return self.remove_na_posicao(i)

    def recupera_chave(self, k: Any, *, se_ausente: str = "erro") -> Any:
        return self.remove_chave(k, se_ausente=se_ausente)

    # ------------------------------------------------------------------
    # (7) Consulta (não remove)
    # ------------------------------------------------------------------
    def consulta_inicio(self) -> Any:
        self._exige_nao_vazia()
        return self._primeiro_no().dado

    def consulta_fim(self) -> Any:
        self._exige_nao_vazia()
        return self._no_posicao(self._tamanho - 1).dado

    def consulta_posicao(self, i: int) -> Any:
        self._valida_posicao(i)
        return self._no_posicao(i).dado

    def indice_da_chave(self, k: Any, a_partir_de: int = 0) -> Optional[int]:
        """Posição da primeira ocorrência de ``k`` em ``[a_partir_de, n)`` ou None."""
        nos = islice(self._nos(), a_partir_de, None)
        for i, no in enumerate(nos, start=a_partir_de):
            if self._chave(no.dado) == k:
                return i
        return None

    def consulta_chave(self, k: Any, *, se_ausente: str = "erro") -> Any:
        """Primeiro item de chave ``k`` (sem removê-lo).

        Reinicia o cursor de ``consulta_proxima``. ``se_ausente="erro"`` lança
        ``ChaveNaoEncontradaError``; ``"none"`` devolve ``None``.
        """
        self._valida_modo(se_ausente, ("erro", "none"))
        self._cursor = None
        return self._consulta_a_partir_de(k, 0, se_ausente)

    def consulta_proxima(self, k: Any, *, se_ausente: str = "erro") -> Any:
        """Próximo item de chave ``k`` a partir da última posição encontrada.

        Se não houve consulta anterior para ``k`` (ou a estrutura foi alterada
        depois dela), começa do início. Esgotadas as ocorrências, lança
        ``ChaveNaoEncontradaError`` (ou devolve None) e reinicia o cursor.
        """
        self._valida_modo(se_ausente, ("erro", "none"))
        inicio = 0
        if (self._cursor is not None and self._cursor[0] == k
                and self._cursor[2] == self._versao):
            inicio = self._cursor[1] + 1
        return self._consulta_a_partir_de(k, inicio, se_ausente)

    def _consulta_a_partir_de(self, k, inicio, se_ausente) -> Any:
        i = self.indice_da_chave(k, inicio)
        if i is None:
            self._cursor = None
            if se_ausente == "none":
                return None
            raise ChaveNaoEncontradaError(f"chave {k!r} não encontrada")
        self._cursor = (k, i, self._versao)
        return self._no_posicao(i).dado

    def ocorrencias(self, k: Any) -> Iterator[Any]:
        """Iterador sobre *todos* os itens de chave ``k`` (não usa o cursor)."""
        return (d for d in self if self._chave(d) == k)

    # ------------------------------------------------------------------
    # Interface de sequência / iterator / indexação "[]"
    # ------------------------------------------------------------------
    def __iter__(self) -> Iterator[Any]:
        return (no.dado for no in self._nos())

    def __reversed__(self) -> Iterator[Any]:
        return reversed(list(self))

    def __getitem__(self, i: int) -> Any:
        return self.consulta_posicao(i)

    def __setitem__(self, i: int, dado: Any) -> None:
        self.atualiza_posicao(i, dado)

    def __delitem__(self, i: int) -> None:
        self.remove_na_posicao(i)

    def __contains__(self, k: Any) -> bool:
        """``k in estrutura`` testa a existência de um item com a **chave** k."""
        return self.indice_da_chave(k) is not None

    def __repr__(self) -> str:
        return f"{type(self).__name__}({list(self)!r})"

    # ------------------------------------------------------------------
    # Troca e ordenação (por troca de posições sucessivas)
    # ------------------------------------------------------------------
    @staticmethod
    def _troca_nos_sucessivos(a, b) -> None:
        """Troca os dados de dois nós sucessivos em O(1)."""
        a.dado, b.dado = b.dado, a.dado

    def troca(self, i: int) -> None:
        """Troca os itens das posições ``i`` e ``i+1`` (0 ≤ i ≤ n-2)."""
        if (not isinstance(i, int) or isinstance(i, bool)
                or not 0 <= i < self._tamanho - 1):
            raise PosicaoInvalidaError(
                f"não há par de posições sucessivas a partir de {i!r} "
                f"(comprimento {self._tamanho})")
        a = self._no_posicao(i)
        self._troca_nos_sucessivos(a, a.prox)
        self._modificou()

    def ordena(self, *, chave: Optional[Callable] = None, reverso: bool = False) -> None:
        """Ordenação por bolha (estável, in-place, O(n²) pior caso, O(n) melhor).

        Percorre os nós mantendo o ponteiro do par corrente e usa
        :meth:`_troca_nos_sucessivos` (a mesma troca de ``troca``) sem
        recomeçar a busca da posição, evitando O(n³).
        """
        f = chave or self._chave
        n = self._tamanho
        for passada in range(n - 1):
            trocou = False
            a = self._primeiro_no()
            for _ in range(n - 1 - passada):
                b = a.prox
                va, vb = f(a.dado), f(b.dado)
                if (va < vb) if reverso else (va > vb):
                    self._troca_nos_sucessivos(a, b)
                    trocou = True
                a = b
            if not trocou:
                break
        self._modificou()

    def esta_ordenada(self, *, chave: Optional[Callable] = None, reverso: bool = False) -> bool:
        f = chave or self._chave
        anterior = None
        primeiro = True
        for d in self:
            v = f(d)
            if not primeiro and ((v > anterior) if reverso else (v < anterior)):
                return False
            anterior, primeiro = v, False
        return True
