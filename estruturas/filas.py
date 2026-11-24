"""Fila simples (FIFO) e fila dupla (deque), derivadas das listas encadeadas.

* :class:`Fila` herda de ``ListaEncadeadaSimples``: ``enfileira`` no fim e
  ``desenfileira`` no início, ambos O(1) graças aos ponteiros ``_inicio`` e
  ``_fim``.
* :class:`Deque` herda de ``ListaEncadeadaDupla``: as quatro operações de
  extremidade são O(1) (a remoção no fim só é O(1) porque há ``ant``).

Por herdarem da lista, as filas continuam oferecendo remoção/consulta por
posição e por chave. Isso é intencional: o problema do bandejão precisa
retirar da fila quem desiste (remoção no meio).
"""
from typing import Any

from .listas import ListaEncadeadaDupla, ListaEncadeadaSimples


class Fila(ListaEncadeadaSimples):
    """Fila FIFO: o primeiro a entrar é o primeiro a sair."""

    def enfileira(self, dado: Any) -> None:
        """Insere no fim da fila (*overflow* se cheia)."""
        self.insere_no_fim(dado)

    def desenfileira(self) -> Any:
        """Remove e devolve o item da frente (*underflow* se vazia)."""
        return self.remove_do_inicio()

    def frente(self) -> Any:
        """Item da frente, sem removê-lo."""
        return self.consulta_inicio()

    def tras(self) -> Any:
        """Último item da fila, sem removê-lo."""
        return self.consulta_fim()


class Deque(ListaEncadeadaDupla):
    """Fila dupla: inserção e remoção em ambas as extremidades."""

    def insere_frente(self, dado: Any) -> None:
        self.insere_no_inicio(dado)

    def insere_tras(self, dado: Any) -> None:
        self.insere_no_fim(dado)

    def remove_frente(self) -> Any:
        return self.remove_do_inicio()

    def remove_tras(self) -> Any:
        return self.remove_do_fim()

    def frente(self) -> Any:
        return self.consulta_inicio()

    def tras(self) -> Any:
        return self.consulta_fim()
