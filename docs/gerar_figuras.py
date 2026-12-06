"""Gera as imagens (concatenação e sweep) usadas no relatório.

Uso (na raiz do repositório):  python -m docs.gerar_figuras

Exemplo de sweep usado no relatório (§4): o lado direito do quadrado unitário desliza pela trajetória
TRAJETORIA_SWEEP; as duas imagens vão para docs/evidencias/ (exemplo_sweep_alternativo*.png).
sweep_antes.png / sweep_depois.png (exemplo anterior, [(0,0),(2,0),(3,2)]) continuam sendo gerados.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon

from aplicacoes.editor_figuras import EditorDeFiguras
from aplicacoes.figura import Figura

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, "docs", "figuras")
os.makedirs(DEST, exist_ok=True)

Q = [(0, 0), (1, 0), (1, 1), (0, 1)]

ed = EditorDeFiguras()
ed.cria("A", Q)
ed.cria("B", [(2, 0), (3, 0), (3, 1), (2, 1)])
ed.desenha(os.path.join(DEST, "concat_antes.png"), ["A", "B"])
ed.concatena("A", "B", 1, 3, "A+B")
ed.desenha(os.path.join(DEST, "concat_depois.png"), ["A+B"])

ed2 = EditorDeFiguras()
ed2.cria("q", Q)
ed2.desenha(os.path.join(DEST, "sweep_antes.png"), ["q"])
ed2.desliza_lado("q", 1, [(0, 0), (2, 0), (3, 2)])
ed2.desenha(os.path.join(DEST, "sweep_depois.png"), ["q"])

EVID = os.path.join(RAIZ, "docs", "evidencias")
TRAJETORIA_SWEEP = [(0, 0), (1, 1), (2, -1), (3, 2), (4, 3), (5, 1)]


def figura_sweep_trajetoria(saida, T=TRAJETORIA_SWEEP):
    """Trajetória do sweep no plano: pontos P0..Pk, setas e (ΔX, ΔY) de cada etapa."""

    AZUL, LARANJA, CINZA = "#2b6cb0", "#c05621", "#4a5568"
    fig, ax = plt.subplots(figsize=(9, 6.6), dpi=150)

    # eixos e grade
    ax.set_xlim(-1.4, 6.2); ax.set_ylim(-2.2, 4.2)
    ax.set_aspect("equal")
    ax.set_xticks(range(-1, 7)); ax.set_yticks(range(-2, 5))
    ax.grid(True, color="#d9dde3", linewidth=0.8, zorder=0)
    ax.axhline(0, color="#555", linewidth=1.1, zorder=1)
    ax.axvline(0, color="#555", linewidth=1.1, zorder=1)
    ax.set_xlabel("X", fontsize=12, fontweight="bold")
    ax.set_ylabel("Y", fontsize=12, fontweight="bold", rotation=0, labelpad=12)
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)

    # segmentos com seta (sentido do deslocamento)
    for (x0, y0), (x1, y1) in zip(T, T[1:]):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), zorder=3,
                    arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=2.2, mutation_scale=18,
                                    shrinkA=7, shrinkB=7))

    # pontos
    xs, ys = zip(*T)
    ax.scatter(xs[1:], ys[1:], s=60, color=AZUL, edgecolor="white", linewidth=1.2, zorder=4)
    ax.scatter([xs[0]], [ys[0]], s=170, color=LARANJA, edgecolor="black", linewidth=1.2,
               marker="o", zorder=5)

    # rótulos dos pontos: (deslocamento em pontos tipográficos, alinhamento)
    pos = {0: ((-12, -16), "right", "top"), 1: ((0, 13), "center", "bottom"),
           2: ((0, -13), "center", "top"), 3: ((12, -6), "left", "top"),
           4: ((0, 13), "center", "bottom"), 5: ((12, 0), "left", "center")}
    for k, (x, y) in enumerate(T):
        (dx, dy), ha, va = pos[k]
        cor = LARANJA if k == 0 else "black"
        txt = f"P{k} ({x}, {y})" + ("\ninício" if k == 0 else "")
        ax.annotate(txt, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                    fontsize=10.5, fontweight="bold", color=cor, zorder=6)

    # rótulos dos deslocamentos, no meio de cada segmento, afastados para o lado livre
    lados = {0: (-0.55, 0.35), 1: (-0.55, -0.35), 2: (0.62, -0.25), 3: (-0.5, 0.42), 4: (0.6, 0.42)}
    for k, ((x0, y0), (x1, y1)) in enumerate(zip(T, T[1:])):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ox, oy = lados[k]
        ax.text(mx + ox, my + oy, f"ΔX={x1 - x0:+d}\nΔY={y1 - y0:+d}", ha="center", va="center",
                fontsize=9, color=CINZA, zorder=6,
                bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="#cbd2d9", linewidth=0.8))

    ax.set_title("Exemplo complementar de sweep: trajetória [(0,0), (1,1), (2,-1), (3,2), (4,3), (5,1)]\n"
                 "deslocamento acumulado no passo m = Pm − P0   (X avança +1 por etapa; Y sobe e desce)",
                 fontsize=10.5, pad=12)
    fig.tight_layout()
    fig.savefig(saida, dpi=150)
    plt.close(fig)


def figura_sweep_quadrado(saida, T=TRAJETORIA_SWEEP):
    """Quadrado unitário antes/depois de desliza_lado(1, T), calculado pela própria Figura."""
    Q = [(0, 0), (1, 0), (1, 1), (0, 1)]

    antes = Figura("q", Q)
    depois = Figura("q", Q)
    depois.desliza_lado(1, T)                       # lado 1 = aresta (1,0)-(1,1): o lado direito
    V = [(p.x, p.y) for p in depois.vertices()]

    AZUL, LARANJA, VERDE, CINZA = "#2b6cb0", "#c05621", "#2f855a", "#718096"
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5.4), dpi=150,
                                 gridspec_kw=dict(width_ratios=[4.4, 8.4]))

    def prepara(ax, xlim, ylim, titulo):
        ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal")
        ax.set_xticks(range(int(xlim[0]) + 1, int(xlim[1]) + 1))
        ax.set_yticks(range(int(ylim[0]) + 1, int(ylim[1]) + 1))
        ax.grid(True, color="#d9dde3", linewidth=0.8, zorder=0)
        ax.axhline(0, color="#888", linewidth=1, zorder=1); ax.axvline(0, color="#888", linewidth=1, zorder=1)
        ax.set_xlabel("X", fontweight="bold"); ax.set_ylabel("Y", fontweight="bold", rotation=0, labelpad=10)
        for lado in ("top", "right"):
            ax.spines[lado].set_visible(False)
        ax.set_title(titulo, fontsize=11, pad=10)

    # ---------------- antes
    prepara(a1, (-1.2, 3.2), (-2.2, 4.8), "Antes: quadrado unitário\nlado varrido = aresta direita (1,0)–(1,1)")
    a1.add_patch(Polygon(Q, closed=True, facecolor="#e2ecf7", edgecolor=AZUL, lw=2, zorder=2))
    a1.plot([1, 1], [0, 1], color=LARANJA, lw=4, zorder=3, solid_capstyle="round")
    for (x, y), (dx, dy), ha in [((0, 0), (-6, -6), "right"), ((1, 0), (6, -6), "left"),
                                 ((1, 1), (6, 6), "left"), ((0, 1), (-6, 6), "right")]:
        a1.plot(x, y, "o", color=AZUL, ms=5, zorder=4)
        a1.annotate(f"({x}, {y})", (x, y), xytext=(dx, dy), textcoords="offset points",
                    ha=ha, va="top" if dy < 0 else "bottom", fontsize=9)
    a1.annotate("lado" + chr(10) + "varrido", (1.08, 0.5), xytext=(1.85, 0.5), fontsize=9.5, color=LARANJA, fontweight="bold",
                ha="left", va="center", arrowprops=dict(arrowstyle="->", color=LARANJA, lw=1.3))

    # ---------------- depois
    prepara(a2, (-1.2, 7.2), (-2.2, 4.8),
            f"Depois: desliza_lado(1, {T})\n{len(V)} vértices, área {depois.area():g}")
    a2.add_patch(Polygon(V, closed=True, facecolor="#e2ecf7", edgecolor=AZUL, lw=2, zorder=2))
    a2.add_patch(Polygon(Q, closed=True, fill=False, edgecolor=CINZA, lw=1.2, ls="--", zorder=3))
    # posições intermediárias do lado (P0..P5) e trajetória das duas extremidades
    for k, (tx, ty) in enumerate(T):
        xb, y0, y1 = 1 + tx, 0 + ty, 1 + ty
        final = k == len(T) - 1
        a2.plot([xb, xb], [y0, y1], color=VERDE if final else LARANJA, lw=4 if final or k == 0 else 2.2,
                alpha=1 if final or k == 0 else 0.55, zorder=4, solid_capstyle="round")
        off, ha, va = ((-8, -4), "right", "top") if k == 2 else ((0, 5), "center", "bottom")
        a2.annotate(f"P{k}", (xb, y1), xytext=off, textcoords="offset points", ha=ha, va=va,
                    fontsize=8.5, fontweight="bold", color=VERDE if final else LARANJA, zorder=6)
    for (x0, y0), (x1, y1) in zip(T, T[1:]):          # setas: caminho da extremidade inferior (1,0)
        a2.annotate("", xy=(1 + x1, y1), xytext=(1 + x0, y0), zorder=5,
                    arrowprops=dict(arrowstyle="-|>", color="#1a365d", lw=1.4, mutation_scale=12,
                                    shrinkA=3, shrinkB=3, ls=(0, (4, 2))))
    a2.plot(*zip(*V), "o", color=AZUL, ms=3.5, zorder=5)

    leg = [Line2D([], [], color=CINZA, ls="--", lw=1.2, label="quadrado original"),
           Line2D([], [], color=LARANJA, lw=4, label="lado na posição inicial (P0)"),
           Line2D([], [], color=LARANJA, lw=2.2, alpha=0.55, label="lado nas posições P1–P4"),
           Line2D([], [], color=VERDE, lw=4, label="lado na posição final (P5)"),
           Line2D([], [], color="#1a365d", lw=1.4, ls=(0, (4, 2)), marker=">", ms=5,
                  label="trajetória da extremidade (1,0)")]
    a2.legend(handles=leg, loc="upper left", fontsize=8.3, framealpha=0.95)

    fig.suptitle("Exemplo complementar de sweep: o lado direito do quadrado acompanha a trajetória "
                 "(deslocamento no passo m = Pm − P0)", fontsize=11.5)
    fig.tight_layout()
    fig.savefig(saida, dpi=150)
    plt.close(fig)


figura_sweep_trajetoria(os.path.join(EVID, "exemplo_sweep_alternativo.png"))
figura_sweep_quadrado(os.path.join(EVID, "exemplo_sweep_alternativo_quadrado.png"))
print("imagens em", DEST, "e", EVID)
