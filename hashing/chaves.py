"""Conversão de chaves em inteiros não negativos, de forma determinística.

As funções de hash (``funcoes.py``) operam sobre inteiros. Chaves inteiras
(por exemplo, o DRE) são usadas diretamente; textos e tuplas de textos (um
registro de CSV) são convertidos por um polinômio módulo o primo de Mersenne
2**61 - 1.

A conversão não precisa ser injetora: a tabela sempre compara as chaves
originais, então dois valores que dão o mesmo inteiro só geram uma colisão.

O ``hash()`` embutido do Python **não** é usado: para ``str`` ele muda a cada
execução (PYTHONHASHSEED aleatório), o que tornaria colisões, experimentos e
testes irreproduzíveis.
"""
from typing import Any

PRIMO_MERSENNE = (1 << 61) - 1
_BASE_TUPLA = 1_000_000_007        # base do polinômio para tuplas (primo)


def _texto_para_inteiro(texto: str) -> int:
    """Polinômio de base 256 sobre os bytes UTF-8, módulo 2**61 − 1.

    ``int.from_bytes`` faz a conta em C; o laço byte a byte em Python era o
    gargalo da deduplicação (quase metade do tempo total).
    """
    return int.from_bytes(texto.encode("utf-8"), "big") % PRIMO_MERSENNE


def chave_para_inteiro(chave: Any) -> int:
    """Inteiro não negativo que representa ``chave`` (sempre o mesmo, entre execuções).

    * ``int`` (exceto ``bool``): o próprio valor; negativos usam o valor absoluto;
    * ``str``: polinômio sobre os bytes UTF-8;
    * ``tuple``/``list``: combinação polinomial dos elementos (a ordem importa).
    """
    if isinstance(chave, bool):
        raise TypeError("bool não é aceito como chave")
    if isinstance(chave, int):
        return chave if chave >= 0 else -chave
    if isinstance(chave, str):
        return _texto_para_inteiro(chave)
    if isinstance(chave, (tuple, list)):
        h = len(chave)
        for elemento in chave:
            h = (h * _BASE_TUPLA + chave_para_inteiro(elemento)) % PRIMO_MERSENNE
        return h
    raise TypeError(f"tipo de chave não suportado: {type(chave).__name__}")
