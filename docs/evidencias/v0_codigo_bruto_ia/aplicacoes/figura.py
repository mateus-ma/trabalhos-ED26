"""Figura plana (aberta ou fechada) armazenada em lista duplamente encadeada.

* Figura **fechada** → ``ListaCircularDupla`` (o último vértice liga ao
  primeiro; não se repete o primeiro ponto no fim).
* Figura **aberta** → ``ListaEncadeadaDupla``.

Todas as edições validam que o percurso não se auto-intersecta e, se a
validação falhar, a figura permanece intacta (``FiguraInvalidaError``).
"""
from typing import Iterable, Iterator, List, Optional, Sequence, Tuple

from estruturas import ListaCircularDupla, ListaEncadeadaDupla

from .geometria import (Ponto, area_assinada, como_ponto, orientacao,
                        tem_autointerseccao)


class FiguraInvalidaError(ValueError):
    """Figura degenerada ou com arestas que se cruzam."""


def _valida(pts: Sequence[Ponto], fechada: bool) -> None:
    minimo = 3 if fechada else 2
    if len(pts) < minimo:
        raise FiguraInvalidaError(
            f"figura {'fechada' if fechada else 'aberta'} exige ao menos {minimo} vértices")
    if tem_autointerseccao(pts, fechada):
        raise FiguraInvalidaError("o percurso dos vértices tem arestas se cruzando")


class Figura:
    def __init__(self, nome: str, pontos: Iterable, fechada: bool = True) -> None:
        pts = [como_ponto(p) for p in pontos]
        if fechada and len(pts) > 1 and pts[0] == pts[-1]:
            pts.pop()      # "último ponto igual ao primeiro" informa figura fechada
        _valida(pts, fechada)
        self.nome = nome
        self.fechada = fechada
        self._monta(pts)

    @property
    def chave(self) -> str:
        return self.nome

    def _monta(self, pts: List[Ponto]) -> None:
        classe = ListaCircularDupla if self.fechada else ListaEncadeadaDupla
        self.pontos = classe(pts)

    def __len__(self) -> int:
        return len(self.pontos)

    def vertices(self) -> List[Ponto]:
        return list(self.pontos)

    def arestas(self) -> Iterator[Tuple[Ponto, Ponto]]:
        v = self.vertices()
        n = len(v)
        for i in range(n if self.fechada else n - 1):
            yield v[i], v[(i + 1) % n]

    def perimetro(self) -> float:
        """Soma dos comprimentos das arestas (inclui o fecho se fechada)."""
        return sum(a.distancia(b) for a, b in self.arestas())

    def area(self) -> float:
        return abs(area_assinada(self.vertices())) if self.fechada else 0.0

    def copia(self, nome: Optional[str] = None) -> "Figura":
        return Figura(nome or self.nome, self.vertices(), self.fechada)

    def __repr__(self) -> str:
        tipo = "fechada" if self.fechada else "aberta"
        return f"Figura({self.nome!r}, {tipo}, {[tuple(p) for p in self.pontos]})"

    # ------------------------------------------------------------------
    # Edições
    # ------------------------------------------------------------------
    def _intervalo(self, i: Optional[int], j: Optional[int]) -> range:
        n = len(self)
        if i is None and j is None:
            return range(n)
        i = 0 if i is None else i
        j = i if j is None else j
        if not 0 <= i <= j < n:
            raise IndexError(f"intervalo de vértices [{i}, {j}] inválido (n={n})")
        return range(i, j + 1)

    def _substitui(self, novos: List[Ponto]) -> None:
        _valida(novos, self.fechada)
        self._monta(novos)

    def altera_vertice(self, i: int, x: float, y: float) -> None:
        """Move o vértice ``i`` para (x, y)."""
        v = self.vertices()
        if not 0 <= i < len(v):
            raise IndexError(f"vértice {i} inexistente")
        v[i] = Ponto(x, y)
        _valida(v, self.fechada)
        self.pontos.atualiza_posicao(i, v[i])

    def transladar(self, vx: float, vy: float, i: Optional[int] = None,
                   j: Optional[int] = None) -> None:
        """Desloca pelo vetor (vx, vy): um vértice (i), uma subsequência
        consecutiva (i..j, inclusive) ou a figura toda (sem i, j)."""
        alvo = set(self._intervalo(i, j))
        v = [p + Ponto(vx, vy) if k in alvo else p
             for k, p in enumerate(self.vertices())]
        self._substitui(v)

    def escalar(self, fator: float, i: Optional[int] = None, j: Optional[int] = None,
                centro: Optional[Ponto] = None) -> None:
        """Amplia/reduz por ``fator`` > 0 em torno de ``centro`` (padrão: média
        dos vértices afetados)."""
        if fator <= 0:
            raise ValueError("fator de escala deve ser positivo")
        v = self.vertices()
        alvo = list(self._intervalo(i, j))
        if centro is None:
            centro = Ponto(sum(v[k].x for k in alvo) / len(alvo),
                           sum(v[k].y for k in alvo) / len(alvo))
        centro = como_ponto(centro)
        for k in alvo:
            v[k] = Ponto(centro.x + fator * (v[k].x - centro.x),
                         centro.y + fator * (v[k].y - centro.y))
        self._substitui(v)

    def concatena(self, outra: "Figura", i: int, j: int,
                  nome: Optional[str] = None) -> "Figura":
        """Une duas figuras fechadas apagando a aresta (i, i+1) de ``self`` e a
        aresta (j, j+1) de ``outra`` e ligando suas extremidades.

        Dois quadrados lado a lado geram um retângulo de 8 vértices. Se as
        orientações forem opostas, ``outra`` é percorrida ao contrário. Devolve
        uma nova figura; as originais não mudam.
        """
        if not (self.fechada and outra.fechada):
            raise FiguraInvalidaError("concatenação exige duas figuras fechadas")
        a, b = self.vertices(), outra.vertices()
        na, nb = len(a), len(b)
        if not (0 <= i < na and 0 <= j < nb):
            raise IndexError("índice de aresta inexistente")
        if area_assinada(a) * area_assinada(b) < 0:
            b = b[::-1]
            j = (nb - 2 - j) % nb
        ord_a = [a[(i + 1 + k) % na] for k in range(na)]   # termina em a[i]
        ord_b = [b[(j + 1 + k) % nb] for k in range(nb)]   # termina em b[j]
        return Figura(nome or f"{self.nome}+{outra.nome}", ord_a + ord_b, True)

    def desliza_lado(self, i: int, trajetoria: Sequence, simplificar: bool = True) -> None:
        """Sweep: desliza a aresta (i, i+1) ao longo de ``trajetoria``.

        ``trajetoria`` é uma lista de pontos ``[t0, t1, ..., tk]`` (k ≥ 1); o
        deslocamento acumulado no passo m é ``tm - t0``. A aresta é substituída
        pelo caminho de cada extremidade e pela aresta final deslocada, de modo
        que a figura "estica" acompanhando o caminho. Vértices intermediários
        colineares criados pelo sweep são descartados se ``simplificar``.
        """
        t = [como_ponto(p) for p in trajetoria]
        if len(t) < 2:
            raise ValueError("a trajetória precisa de ao menos 2 pontos")
        v = self.vertices()
        n = len(v)
        limite = n if self.fechada else n - 1
        if not 0 <= i < limite:
            raise IndexError(f"aresta {i} inexistente")
        pa, pb = v[i], v[(i + 1) % n]
        desloc = [p - t[0] for p in t[1:]]
        ida = [pa + d for d in desloc]
        volta = [pb + d for d in reversed(desloc)]
        novos = [(p, False) for p in v[:i + 1]]
        novos += [(p, True) for p in ida + volta]
        novos += [(p, False) for p in v[i + 1:]]
        if simplificar:
            novos = self._remove_colineares_novos(novos)
        self._substitui([p for p, _ in novos])

    def _remove_colineares_novos(self, itens):
        mudou = True
        while mudou:
            mudou = False
            n = len(itens)
            for k in range(n):
                if not itens[k][1]:
                    continue
                if not self.fechada and k in (0, n - 1):
                    continue
                ant, atual, post = itens[k - 1][0], itens[k][0], itens[(k + 1) % n][0]
                if atual == ant or atual == post or orientacao(ant, atual, post) == 0:
                    itens = itens[:k] + itens[k + 1:]
                    mudou = True
                    break
        return itens
