"""Endereçamento em balde (*bucket*).

A tabela tem ``m`` baldes; cada balde é uma lista de ``tamanho_balde``
posições. A chave vai para o balde ``h = funcao(k, m)``; se ele estiver
cheio, para o próximo (transbordamento linear entre baldes). O custo é medido
em *baldes acessados*: num arquivo em disco, cada balde é um bloco lido de uma
vez, e as comparações dentro dele são baratas.

Dentro de um balde as posições são preenchidas da esquerda para a direita;
uma posição ``None`` (nunca usada) indica que nenhuma chave transbordou para
além deste balde, e a busca pode parar. Remoção por lápide.
"""
from typing import Any, Iterator, Optional, Tuple

from .base import CHEIA, NOVO, REMOVIDO, Entrada, TabelaHash


class TabelaBaldes(TabelaHash):
    carga_max_padrao = 0.8
    nome_metodo = "baldes"

    def __init__(self, capacidade: int = 11, funcao=None, tamanho_balde: int = 4,
                 politica=None, redimensiona: bool = True) -> None:
        if tamanho_balde < 1:
            raise ValueError("tamanho_balde deve ser positivo")
        self.tamanho_balde = tamanho_balde
        super().__init__(capacidade, funcao, politica, redimensiona)

    @property
    def capacidade_total(self) -> int:
        return self._m * self.tamanho_balde

    def _cria_armazenamento(self, m: int) -> None:
        self._t = [[None] * self.tamanho_balde for _ in range(m)]
        self._removidos = 0

    def _ocupacao(self) -> int:
        return self._n + self._removidos

    def _insere(self, chave: Any, k: int, dado: Any, se_existir: str) -> Tuple[str, int, bool]:
        m = self._m
        h = self.funcao(k, m)
        livre = None                                   # (balde, posição) da primeira vaga
        sondagens, colidiu = 0, False
        for i in range(m):
            b = (h + i) % m
            balde = self._t[b]
            sondagens += 1
            terminou = False
            for s, e in enumerate(balde):
                if e is None:
                    if livre is None:
                        livre = (b, s)
                    terminou = True
                    break
                if e is REMOVIDO:
                    if livre is None:
                        livre = (b, s)
                    continue
                if e.k == k and e.chave == chave:
                    return self._trata_igual(e, chave, dado, se_existir), sondagens, colidiu
                if i == 0:
                    colidiu = True
            if terminou:
                break
        if livre is None:
            return CHEIA, sondagens, colidiu
        b, s = livre
        if self._t[b][s] is REMOVIDO:
            self._removidos -= 1
        self._t[b][s] = Entrada(chave, dado, k)
        return NOVO, sondagens, colidiu

    def _localiza(self, chave: Any, k: int) -> Tuple[Optional[Tuple[int, int]], int]:
        m = self._m
        h = self.funcao(k, m)
        sondagens = 0
        for i in range(m):
            b = (h + i) % m
            sondagens += 1
            for s, e in enumerate(self._t[b]):
                if e is None:
                    return None, sondagens
                if e is not REMOVIDO and e.k == k and e.chave == chave:
                    return (b, s), sondagens
        return None, sondagens

    def _busca(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        pos, sondagens = self._localiza(chave, k)
        return (self._t[pos[0]][pos[1]] if pos else None), sondagens

    def _remove(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        pos, sondagens = self._localiza(chave, k)
        if pos is None:
            return None, sondagens
        b, s = pos
        entrada = self._t[b][s]
        self._t[b][s] = REMOVIDO
        self._removidos += 1
        return entrada, sondagens

    def _depois_de_remover(self) -> None:
        if self._removidos > self.capacidade_total // 4:
            self._rehash(self._m, self.funcao, "redimensionamento", {"motivo": "limpeza de lápides"})

    def _entradas(self) -> Iterator[Entrada]:
        for balde in self._t:
            for e in balde:
                if e is not None and e is not REMOVIDO:
                    yield e
