"""Funções de hash (de dispersão, ou de escrutínio) intercambiáveis.

Todas recebem um inteiro não negativo ``k`` (ver ``chaves.py``) e o tamanho
``m`` da tabela, e devolvem um índice em ``[0, m)``. São objetos chamáveis, para
que o programador escolha a mais adequada ao domínio da chave (requisito 3 do
enunciado) e para que a tabela possa trocá-la quando houver colisões demais.

Métodos implementados (nomes usados em ``por_nome``):

* ``divisao``         k mod m (m primo distribui melhor);
* ``multiplicacao``   ⌊m · frac(k·A)⌋, A = (√5 − 1)/2 (Knuth), em aritmética inteira;
* ``dobra``           soma dos grupos de dígitos de k (enlaçamento deslocado), mod m;
* ``meio_quadrado``   dígitos centrais de k², mod m;
* ``extracao``        dígitos de k em posições escolhidas, mod m;
* ``raiz``            ⌊m · frac(√k)⌋, em aritmética inteira;
* ``universal``       ((a·k + b) mod p) mod m, com a, b sorteados e p = 2**61 − 1.
"""
import math
import random
from typing import Dict, Optional, Sequence, Type

from .chaves import PRIMO_MERSENNE

_BITS = 64
_A_KNUTH = int(((math.sqrt(5) - 1) / 2) * (1 << _BITS))      # A em ponto fixo de 64 bits


def _digitos(m: int) -> int:
    """Quantidade de dígitos decimais necessária para cobrir [0, m)."""
    return max(1, len(str(max(m - 1, 1))))


class FuncaoHash:
    """Base das funções de hash. Subclasses implementam ``indice(k, m)``."""
    nome = "base"

    def __call__(self, k: int, m: int) -> int:
        if m <= 0:
            raise ValueError("tamanho da tabela deve ser positivo")
        if k < 0:
            raise ValueError("a chave numérica deve ser não negativa")
        return self.indice(k, m) % m

    def indice(self, k: int, m: int) -> int:        # pragma: no cover - abstrato
        raise NotImplementedError

    def renovada(self) -> "FuncaoHash":
        """Uma nova função para o rehash. Por padrão, a universal (semente fixa: reprodutível)."""
        return Universal(semente=1)

    def __repr__(self) -> str:
        return f"{type(self).__name__}()"


class Divisao(FuncaoHash):
    nome = "divisao"

    def indice(self, k, m):
        return k % m


class Multiplicacao(FuncaoHash):
    nome = "multiplicacao"

    def indice(self, k, m):
        frac = (k * _A_KNUTH) & ((1 << _BITS) - 1)      # parte fracionária de k·A, em 64 bits
        return (frac * m) >> _BITS


class Dobra(FuncaoHash):
    """Enlaçamento deslocado: corta k em grupos de ``d`` dígitos e soma os grupos."""
    nome = "dobra"

    def __init__(self, grupo: Optional[int] = None) -> None:
        self.grupo = grupo

    def indice(self, k, m):
        d = self.grupo or _digitos(m)
        texto = str(k)
        soma = sum(int(texto[i:i + d]) for i in range(0, len(texto), d))
        return soma % m


class MeioQuadrado(FuncaoHash):
    """Eleva k ao quadrado e extrai os dígitos centrais (tantos quantos m exige)."""
    nome = "meio_quadrado"

    def indice(self, k, m):
        r = _digitos(m)
        q = str(k * k)
        if len(q) <= r:
            return int(q) % m
        inicio = (len(q) - r) // 2
        return int(q[inicio:inicio + r]) % m


class Extracao(FuncaoHash):
    """Usa apenas os dígitos de k nas ``posicoes`` dadas (0 = dígito mais à esquerda).

    Sem ``posicoes``, usa os ``r`` dígitos menos significativos (r = dígitos de m).
    Posições que não existem em k são ignoradas.
    """
    nome = "extracao"

    def __init__(self, posicoes: Optional[Sequence[int]] = None) -> None:
        self.posicoes = list(posicoes) if posicoes is not None else None

    def indice(self, k, m):
        texto = str(k)
        if self.posicoes is None:
            return int(texto[-_digitos(m):]) % m
        escolhidos = "".join(texto[i] for i in self.posicoes if i < len(texto))
        return int(escolhidos or "0") % m

    def __repr__(self):
        return f"Extracao(posicoes={self.posicoes})"


class Raiz(FuncaoHash):
    """⌊m · frac(√k)⌋, com √k calculada em ponto fixo (``math.isqrt``)."""
    nome = "raiz"
    _BITS_FRAC = 40

    def indice(self, k, m):
        b = self._BITS_FRAC
        raiz_fixa = math.isqrt(k << (2 * b))             # √k · 2**b
        frac = raiz_fixa & ((1 << b) - 1)
        return (frac * m) >> b


class Universal(FuncaoHash):
    """Família universal de Carter e Wegman: ((a·k + b) mod p) mod m.

    ``a`` e ``b`` são sorteados (com ``semente`` para reprodutibilidade).
    ``renovada()`` sorteia outra função da família: é o que a tabela usa
    quando detecta colisões demais.
    """
    nome = "universal"

    def __init__(self, a: Optional[int] = None, b: Optional[int] = None,
                 semente: Optional[int] = None) -> None:
        self._rng = random.Random(semente)
        self.a = a if a is not None else self._rng.randrange(1, PRIMO_MERSENNE)
        self.b = b if b is not None else self._rng.randrange(0, PRIMO_MERSENNE)
        if not 1 <= self.a < PRIMO_MERSENNE or not 0 <= self.b < PRIMO_MERSENNE:
            raise ValueError("parâmetros fora do intervalo da família universal")

    def indice(self, k, m):
        return ((self.a * k + self.b) % PRIMO_MERSENNE) % m

    def renovada(self) -> "Universal":
        return Universal(semente=self._rng.randrange(1 << 30))

    def __repr__(self):
        return f"Universal(a={self.a}, b={self.b})"


FUNCOES: Dict[str, Type[FuncaoHash]] = {
    c.nome: c for c in (Divisao, Multiplicacao, Dobra, MeioQuadrado, Extracao, Raiz, Universal)
}


def por_nome(nome: str, **parametros) -> FuncaoHash:
    """Instancia uma função de hash pelo nome (``divisao``, ``multiplicacao``, ...)."""
    try:
        return FUNCOES[nome](**parametros)
    except KeyError:
        raise ValueError(f"função de hash desconhecida: {nome!r}; opções: {sorted(FUNCOES)}") from None


# -- auxiliares de tamanho ------------------------------------------------------------
def eh_primo(n: int) -> bool:
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    for d in range(3, math.isqrt(n) + 1, 2):
        if n % d == 0:
            return False
    return True


def proximo_primo(n: int) -> int:
    """Menor primo ≥ n."""
    n = max(2, n)
    while not eh_primo(n):
        n += 1
    return n
