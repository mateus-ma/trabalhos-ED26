"""Hierarquia de estruturas de dados lineares (MAE014 - Tarefa 05)."""
from .base import EstruturaLinear, chave_padrao
from .excecoes import (ChaveNaoEncontradaError, EstruturaCheiaError,
                       EstruturaError, EstruturaVaziaError,
                       PosicaoInvalidaError)
from .filas import Deque, Fila
from .listas import (ListaCircularDupla, ListaEncadeada, ListaEncadeadaDupla,
                     ListaEncadeadaSimples, NoDaLista, NoDaListaDupla)

__all__ = [
    "EstruturaLinear", "chave_padrao", "ListaEncadeada",
    "ListaEncadeadaSimples", "ListaEncadeadaDupla", "ListaCircularDupla",
    "Fila", "Deque", "NoDaLista", "NoDaListaDupla",
    "EstruturaError", "EstruturaVaziaError", "EstruturaCheiaError",
    "PosicaoInvalidaError", "ChaveNaoEncontradaError",
]
