"""Encadeamento: exterior (listas separadas) e interior (coalescido).

**Exterior** (*separate chaining*): cada posição da tabela guarda o início de
uma lista encadeada com as chaves que caíram ali. A tabela nunca "enche"; o
custo de uma busca é 1 + o tamanho da lista percorrida. Com uma função ruim,
todas as chaves caem na mesma lista e a busca vira O(n).

**Interior** (*coalesced hashing*): as listas ficam dentro da própria tabela.
Cada posição tem um campo ``prox`` com o índice da próxima posição da cadeia.
A tabela tem ``m`` endereços (alcançáveis pela função) mais um *porão* de
~16% (Knuth: fator de endereço β ≈ 0,86), usado primeiro pelas colisões. A
posição livre é procurada do fim para o início; quando ela pertence ao
endereço de outra chave, as cadeias se fundem ("coalescem"). Remoção por
lápide, que mantém o ``prox`` para não quebrar a cadeia.
"""
import math
from typing import Any, Iterator, Optional, Tuple

from .base import CHEIA, NOVO, REMOVIDO, Entrada, TabelaHash


class _No:
    __slots__ = ("entrada", "prox")

    def __init__(self, entrada: Entrada, prox: "Optional[_No]") -> None:
        self.entrada, self.prox = entrada, prox


class TabelaEncadeamentoExterior(TabelaHash):
    carga_max_padrao = 1.0
    nome_metodo = "encadeamento exterior"

    def _cria_armazenamento(self, m: int) -> None:
        self._t = [None] * m            # cada posição: primeiro nó da lista (ou None)

    def _insere(self, chave: Any, k: int, dado: Any, se_existir: str) -> Tuple[str, int, bool]:
        j = self.funcao(k, self._m)
        no = self._t[j]
        colidiu = no is not None
        sondagens = 1
        while no is not None:
            e = no.entrada
            if e.k == k and e.chave == chave:
                return self._trata_igual(e, chave, dado, se_existir), sondagens, colidiu
            no = no.prox
            sondagens += 1
        self._t[j] = _No(Entrada(chave, dado, k), self._t[j])    # insere no início da lista
        return NOVO, sondagens, colidiu

    def _busca(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        no = self._t[self.funcao(k, self._m)]
        sondagens = 1
        while no is not None:
            e = no.entrada
            if e.k == k and e.chave == chave:
                return e, sondagens
            no = no.prox
            sondagens += 1
        return None, sondagens

    def _remove(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        j = self.funcao(k, self._m)
        anterior, no = None, self._t[j]
        sondagens = 1
        while no is not None:
            e = no.entrada
            if e.k == k and e.chave == chave:
                if anterior is None:
                    self._t[j] = no.prox
                else:
                    anterior.prox = no.prox
                no.prox = None
                return e, sondagens
            anterior, no = no, no.prox
            sondagens += 1
        return None, sondagens

    def _entradas(self) -> Iterator[Entrada]:
        for no in self._t:
            while no is not None:
                yield no.entrada
                no = no.prox

    def maior_cadeia(self) -> int:
        maior = 0
        for no in self._t:
            tamanho = 0
            while no is not None:
                tamanho += 1
                no = no.prox
            maior = max(maior, tamanho)
        return maior


class TabelaEncadeamentoInterior(TabelaHash):
    carga_max_padrao = 0.9
    nome_metodo = "encadeamento interior"
    FRACAO_PORAO = 0.16

    def _cria_armazenamento(self, m: int) -> None:
        total = m + max(1, math.ceil(self.FRACAO_PORAO * m))
        self._t = [None] * total        # None = livre; REMOVIDO = lápide; Entrada = ocupada
        self._prox = [-1] * total       # índice da próxima posição da cadeia (-1 = fim)
        self._livre = total - 1         # cursor de posições livres (decresce)
        self._removidos = 0

    @property
    def capacidade_total(self) -> int:
        return len(self._t)

    def _ocupacao(self) -> int:
        return self._n + self._removidos

    def _insere(self, chave: Any, k: int, dado: Any, se_existir: str) -> Tuple[str, int, bool]:
        t, prox = self._t, self._prox
        j = self.funcao(k, self._m)
        if t[j] is None:
            t[j] = Entrada(chave, dado, k)
            return NOVO, 1, False
        sondagens, lapide, atual = 1, None, j
        while True:
            e = t[atual]
            if e is REMOVIDO:
                if lapide is None:
                    lapide = atual
            elif e.k == k and e.chave == chave:
                return self._trata_igual(e, chave, dado, se_existir), sondagens, True
            if prox[atual] == -1:
                break
            atual = prox[atual]
            sondagens += 1
        if lapide is not None:                       # reaproveita a lápide (já está na cadeia)
            t[lapide] = Entrada(chave, dado, k)
            self._removidos -= 1
            return NOVO, sondagens, True
        while self._livre >= 0 and t[self._livre] is not None:
            self._livre -= 1
        if self._livre < 0:
            return CHEIA, sondagens, True
        nova = self._livre
        t[nova] = Entrada(chave, dado, k)
        prox[atual] = nova                           # liga no fim da cadeia
        return NOVO, sondagens, True

    def _localiza(self, chave: Any, k: int) -> Tuple[Optional[int], int]:
        t, prox = self._t, self._prox
        atual = self.funcao(k, self._m)
        if t[atual] is None:
            return None, 1
        sondagens = 1
        while atual != -1:
            e = t[atual]
            if e is not REMOVIDO and e.k == k and e.chave == chave:
                return atual, sondagens
            atual = prox[atual]
            if atual != -1:
                sondagens += 1
        return None, sondagens

    def _busca(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        i, sondagens = self._localiza(chave, k)
        return (self._t[i] if i is not None else None), sondagens

    def _remove(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        i, sondagens = self._localiza(chave, k)
        if i is None:
            return None, sondagens
        entrada = self._t[i]
        self._t[i] = REMOVIDO                        # mantém prox[i]: a cadeia continua passando por aqui
        self._removidos += 1
        return entrada, sondagens

    def _depois_de_remover(self) -> None:
        if self._removidos > len(self._t) // 4:
            self._rehash(self._m, self.funcao, "redimensionamento", {"motivo": "limpeza de lápides"})

    def _entradas(self) -> Iterator[Entrada]:
        return (e for e in self._t if e is not None and e is not REMOVIDO)
