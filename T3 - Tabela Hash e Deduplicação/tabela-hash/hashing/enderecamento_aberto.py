"""Endereçamento aberto: as colisões são resolvidas dentro da própria tabela.

A posição de origem é ``h = funcao(k, m)``; havendo colisão, examina-se a
sequência de sondagem:

* ``linear``:     h, h+1, h+2, ...                  (agrupamento primário)
* ``quadratica``: h, h+1, h+4, h+9, ...             (m primo: as (m+1)/2 primeiras
                                                     posições são distintas)
* ``duplo``:      h, h+p, h+2p, ... com p = 1 + (k mod (m−2)) (m primo: percorre tudo)

Remoção por lápide (``REMOVIDO``): a busca não pode parar numa posição
removida, senão perderia chaves inseridas depois dela. A inserção reaproveita
a primeira lápide da sequência, depois de confirmar que a chave não existe.
Quando as lápides passam de 1/4 da tabela, ela é reconstruída.
"""
from typing import Any, Iterator, Optional, Tuple

from .base import CHEIA, NOVO, REMOVIDO, Entrada, TabelaHash

SONDAGENS = ("linear", "quadratica", "duplo")


class TabelaEnderecamentoAberto(TabelaHash):
    carga_max_padrao = 0.7
    nome_metodo = "enderecamento aberto"

    def __init__(self, capacidade: int = 11, funcao=None, sondagem: str = "linear",
                 politica=None, redimensiona: bool = True) -> None:
        if sondagem not in SONDAGENS:
            raise ValueError(f"sondagem deve ser uma de {SONDAGENS}")
        self.sondagem = sondagem
        super().__init__(capacidade, funcao, politica, redimensiona)

    @property
    def carga_max(self) -> float:
        if self.politica.carga_max is not None:
            return self.politica.carga_max
        return 0.5 if self.sondagem == "quadratica" else self.carga_max_padrao

    def _cria_armazenamento(self, m: int) -> None:
        self._t = [None] * m            # None = nunca usada; REMOVIDO = lápide; Entrada = ocupada
        self._removidos = 0

    def _ocupacao(self) -> int:
        return self._n + self._removidos

    def _sequencia(self, k: int) -> Iterator[int]:
        m = self._m
        h = self.funcao(k, m)
        if self.sondagem == "linear":
            for i in range(m):
                yield (h + i) % m
        elif self.sondagem == "quadratica":
            for i in range((m + 1) // 2):
                yield (h + i * i) % m
        else:
            passo = 1 + (k % (m - 2)) if m > 2 else 1
            for i in range(m):
                yield (h + i * passo) % m

    # ------------------------------------------------------------------
    def _insere(self, chave: Any, k: int, dado: Any, se_existir: str) -> Tuple[str, int, bool]:
        t = self._t
        sondagens, colidiu, lapide = 0, False, None
        alvo = None
        for i, j in enumerate(self._sequencia(k)):
            sondagens += 1
            e = t[j]
            if e is None:
                alvo = j if lapide is None else lapide
                break
            if e is REMOVIDO:
                if lapide is None:
                    lapide = j
                continue
            if e.k == k and e.chave == chave:
                return self._trata_igual(e, chave, dado, se_existir), sondagens, colidiu
            if i == 0:
                colidiu = True
        else:
            if lapide is None:
                return CHEIA, sondagens, colidiu
            alvo = lapide
        if t[alvo] is REMOVIDO:
            self._removidos -= 1
        t[alvo] = Entrada(chave, dado, k)
        return NOVO, sondagens, colidiu

    def _localiza(self, chave: Any, k: int) -> Tuple[Optional[int], int]:
        t = self._t
        sondagens = 0
        for j in self._sequencia(k):
            sondagens += 1
            e = t[j]
            if e is None:
                return None, sondagens
            if e is not REMOVIDO and e.k == k and e.chave == chave:
                return j, sondagens
        return None, sondagens

    def _busca(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        j, sondagens = self._localiza(chave, k)
        return (self._t[j] if j is not None else None), sondagens

    def _remove(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        j, sondagens = self._localiza(chave, k)
        if j is None:
            return None, sondagens
        entrada = self._t[j]
        self._t[j] = REMOVIDO
        self._removidos += 1
        return entrada, sondagens

    def _depois_de_remover(self) -> None:
        if self._removidos > self._m // 4:
            self._rehash(self._m, self.funcao, "redimensionamento", {"motivo": "limpeza de lápides"})

    def _entradas(self) -> Iterator[Entrada]:
        return (e for e in self._t if e is not None and e is not REMOVIDO)
