"""Geometria plana mínima: pontos, orientação, interseção de segmentos."""
import math
from dataclasses import dataclass
from typing import Iterator, Sequence, Tuple

EPS = 1e-9


@dataclass(frozen=True)
class Ponto:
    """Ponto (x, y). ``chave`` permite buscá-lo nas listas por coordenadas."""
    x: float
    y: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "x", float(self.x))
        object.__setattr__(self, "y", float(self.y))

    @property
    def chave(self) -> Tuple[float, float]:
        return (self.x, self.y)

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y

    def __add__(self, o: "Ponto") -> "Ponto":
        return Ponto(self.x + o.x, self.y + o.y)

    def __sub__(self, o: "Ponto") -> "Ponto":
        return Ponto(self.x - o.x, self.y - o.y)

    def distancia(self, o: "Ponto") -> float:
        return math.hypot(self.x - o.x, self.y - o.y)


def como_ponto(p) -> Ponto:
    return p if isinstance(p, Ponto) else Ponto(*p)


def _produto_vetorial(a: Ponto, b: Ponto, c: Ponto) -> float:
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def orientacao(a: Ponto, b: Ponto, c: Ponto) -> int:
    """+1 anti-horário, -1 horário, 0 colineares (tolerância relativa)."""
    escala = a.distancia(b) * a.distancia(c)
    v = _produto_vetorial(a, b, c)
    if escala == 0 or abs(v) <= EPS * escala:
        return 0
    return 1 if v > 0 else -1


def _no_segmento(a: Ponto, b: Ponto, p: Ponto) -> bool:
    return (min(a.x, b.x) - EPS <= p.x <= max(a.x, b.x) + EPS
            and min(a.y, b.y) - EPS <= p.y <= max(a.y, b.y) + EPS)


def segmentos_se_tocam(p1: Ponto, p2: Ponto, p3: Ponto, p4: Ponto) -> bool:
    """True se os segmentos p1p2 e p3p4 têm algum ponto em comum."""
    o1, o2 = orientacao(p1, p2, p3), orientacao(p1, p2, p4)
    o3, o4 = orientacao(p3, p4, p1), orientacao(p3, p4, p2)
    if o1 != o2 and o3 != o4:
        return True
    return ((o1 == 0 and _no_segmento(p1, p2, p3))
            or (o2 == 0 and _no_segmento(p1, p2, p4))
            or (o3 == 0 and _no_segmento(p3, p4, p1))
            or (o4 == 0 and _no_segmento(p3, p4, p2)))


def area_assinada(pts: Sequence[Ponto]) -> float:
    """Fórmula do cadarço: >0 anti-horário, <0 horário."""
    n = len(pts)
    return 0.5 * sum(pts[i].x * pts[(i + 1) % n].y - pts[(i + 1) % n].x * pts[i].y
                     for i in range(n))


def _dobra_sobre_si(s: Ponto, u: Ponto, w: Ponto) -> bool:
    """Dois segmentos que partem de s para u e w se sobrepõem (colineares, mesmo sentido)?"""
    a, b = u - s, w - s
    la, lb = math.hypot(a.x, a.y), math.hypot(b.x, b.y)
    cruz = a.x * b.y - a.y * b.x
    return abs(cruz) <= EPS * la * lb and (a.x * b.x + a.y * b.y) > 0


def tem_autointerseccao(pts: Sequence[Ponto], fechada: bool) -> bool:
    """True se o percurso dos pontos tiver arestas se cruzando/tocando/sobrepondo
    ou arestas de comprimento zero. O(n²)."""
    n = len(pts)
    segs = [(pts[i], pts[(i + 1) % n]) for i in range(n if fechada else n - 1)]
    m = len(segs)
    for i in range(m):
        a, b = segs[i]
        if a.distancia(b) <= EPS:
            return True
        for j in range(i + 1, m):
            c, d = segs[j]
            if j == i + 1:                       # vizinhas: compartilham b == c
                if _dobra_sobre_si(b, a, d):
                    return True
            elif fechada and i == 0 and j == m - 1:   # vizinhas pelo fecho: a == d
                if _dobra_sobre_si(a, b, c):
                    return True
            elif segmentos_se_tocam(a, b, c, d):
                return True
    return False
