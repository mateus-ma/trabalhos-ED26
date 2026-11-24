"""Medições simples para o relatório: python -m exemplos.benchmark

Os tempos dependem da máquina; o que importa é a *tendência* ao dobrar n.
"""
import random
import time

from aplicacoes.lista_invertida import ListaInvertida
from estruturas import Fila, ListaEncadeadaDupla, ListaEncadeadaSimples


def cronometra(f, repete=3):
    melhor = float("inf")
    for _ in range(repete):
        t = time.perf_counter()
        f()
        melhor = min(melhor, time.perf_counter() - t)
    return melhor * 1000  # ms


def vocabulario(v, n_palavras, semente=1):
    rng = random.Random(semente)
    return [f"p{rng.randrange(v)}" for _ in range(n_palavras)]


print("== Lista invertida: busca linear de palavra (O(V)) x dicionário auxiliar ==")
print(f"{'V':>6} {'palavras':>9} {'lista (ms)':>11} {'com hash (ms)':>14}")
for v in (250, 500, 1000, 2000):
    palavras = vocabulario(v, 8000)

    def indexa(usar_hash):
        li = ListaInvertida(usar_hash=usar_hash)
        for i, p in enumerate(palavras):
            li.adiciona(p, 1, i)

    print(f"{v:>6} {len(palavras):>9} {cronometra(lambda: indexa(False)):>11.1f} "
          f"{cronometra(lambda: indexa(True)):>14.1f}")

print("\n== Acesso à posição n-1: simples (percorre tudo) x dupla (parte do fim) ==")
print(f"{'n':>7} {'simples (ms)':>13} {'dupla (ms)':>11}")
for n in (2000, 4000, 8000):
    s, d = ListaEncadeadaSimples(range(n)), ListaEncadeadaDupla(range(n))
    # posição n-2 evita o atalho do ponteiro 'fim' da lista simples
    print(f"{n:>7} {cronometra(lambda: [s[n - 2] for _ in range(200)]):>13.2f} "
          f"{cronometra(lambda: [d[n - 2] for _ in range(200)]):>11.2f}")

print("\n== Ordenação por bolha (O(n^2)) ==")
print(f"{'n':>6} {'aleatória (ms)':>15} {'já ordenada (ms)':>17}")
for n in (200, 400, 800):
    rng = random.Random(3)
    base = [rng.random() for _ in range(n)]

    def aleatoria():
        ListaEncadeadaSimples(base).ordena()

    ordenada = ListaEncadeadaSimples(sorted(base))
    print(f"{n:>6} {cronometra(aleatoria):>15.1f} {cronometra(ordenada.ordena):>17.2f}")

print("\n== Fila: n enfileira/desenfileira (O(1) cada) ==")
print(f"{'n':>8} {'total (ms)':>11}")
for n in (20000, 40000, 80000):
    def ciclo():
        f = Fila()
        for i in range(n):
            f.enfileira(i)
        for _ in range(n):
            f.desenfileira()

    print(f"{n:>8} {cronometra(ciclo):>11.1f}")
