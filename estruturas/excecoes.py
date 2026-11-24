"""Exceções de domínio das estruturas lineares.

Todas herdam de :class:`EstruturaError`, de modo que o código cliente pode
capturar qualquer falha da biblioteca com um único ``except``. As exceções de
posição e de chave também herdam de ``IndexError`` e ``LookupError`` para que
o comportamento seja o esperado por quem já conhece as coleções do Python.
"""


class EstruturaError(Exception):
    """Classe base de todos os erros das estruturas lineares."""


class EstruturaVaziaError(EstruturaError):
    """Underflow: operação que exige ao menos um item sobre estrutura vazia."""


class EstruturaCheiaError(EstruturaError):
    """Overflow: inserção em estrutura que já atingiu a sua capacidade."""


class PosicaoInvalidaError(EstruturaError, IndexError):
    """Out of bound: posição fora do intervalo válido da estrutura."""


class ChaveNaoEncontradaError(EstruturaError, LookupError):
    """Nenhum item de dado com a chave pedida foi encontrado."""
