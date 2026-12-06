"""Figuras do relatório, desenhadas a partir dos CSVs dos experimentos (docs/evidencias/e*.csv)."""
import os

from .comum import FIGS, le_csv_resultados

ROTULO_METODO = {"linear": "linear", "quadratica": "quadrática", "duplo": "duplo hash",
                 "exterior": "enc. exterior", "interior": "enc. interior", "baldes": "baldes (4)"}
ROTULO_FUNCAO = {"divisao": "divisão", "multiplicacao": "multiplicação", "dobra": "dobra",
                 "meio_quadrado": "meio-quadrado", "extracao": "extração", "raiz": "raiz",
                 "universal": "universal"}


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def f1_funcoes_x_metodos():
    plt = _plt()
    import matplotlib.colors as mcolors
    linhas = le_csv_resultados("e1_funcoes_x_metodos.csv")
    funcoes = list(dict.fromkeys(l["funcao"] for l in linhas))
    metodos = list(dict.fromkeys(l["metodo"] for l in linhas))
    valor = {(l["funcao"], l["metodo"]): float(l["sondagens_busca"]) for l in linhas}
    matriz = [[valor[(f, m)] for m in metodos] for f in funcoes]
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=150)
    im = ax.imshow(matriz, cmap="YlOrRd", norm=mcolors.LogNorm(vmin=1, vmax=max(max(r) for r in matriz)))
    ax.set_xticks(range(len(metodos)), [ROTULO_METODO[m] for m in metodos], rotation=20, ha="right")
    ax.set_yticks(range(len(funcoes)), [ROTULO_FUNCAO[f] for f in funcoes])
    for i, linha in enumerate(matriz):
        for j, v in enumerate(linha):
            ax.text(j, i, f"{v:.2f}" if v < 100 else f"{v:.0f}", ha="center", va="center", fontsize=8,
                    color="white" if v > 6 else "black")
    fig.colorbar(im, ax=ax, label="sondagens por busca (escala log)")
    n = linhas[0]["n"]
    ax.set_title(f"Custo médio de busca bem-sucedida ({n} DREs, carga 0,5, sem rehash)", fontsize=10)
    fig.tight_layout()
    _salva(fig, plt, "f1_funcoes_x_metodos.png")


def f2_custo_x_carga():
    plt = _plt()
    linhas = le_csv_resultados("e2_custo_x_carga.csv")
    fig, ax = plt.subplots(figsize=(8, 4.6), dpi=150)
    for metodo in dict.fromkeys(l["metodo"] for l in linhas):
        pts = [l for l in linhas if l["metodo"] == metodo]
        x = [float(l["carga"]) for l in pts]
        y = [float(l["sondagens_busca"]) for l in pts]
        linha, = ax.plot(x, y, "o", ms=4, label=ROTULO_METODO[metodo])
        if pts[0]["teorico"]:
            ax.plot(x, [float(l["teorico"]) for l in pts], "-", lw=1.2, color=linha.get_color(), alpha=0.7)
    ax.set_xlabel("fator de carga α")
    ax.set_ylabel("sondagens por busca bem-sucedida")
    ax.set_title("Medido (pontos) × fórmulas de Knuth (linhas), função universal", fontsize=10)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    _salva(fig, plt, "f2_custo_x_carga.png")


def f3_degradacao():
    plt = _plt()
    linhas = le_csv_resultados("e3_degradacao.csv")
    eventos = le_csv_resultados("e3_eventos.csv") if os.path.exists(
        os.path.join(os.path.dirname(FIGS), "evidencias", "e3_eventos.csv")) else []
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.2), dpi=150)
    for cenario in dict.fromkeys(l["cenario"] for l in linhas):
        pts = [l for l in linhas if l["cenario"] == cenario]
        n = [int(l["n"]) for l in pts]
        a1.plot(n, [float(l["sondagens_por_insercao"]) for l in pts], "-o", ms=3, label=cenario)
        a2.plot(n, [float(l["us_por_insercao"]) for l in pts], "-o", ms=3, label=cenario)
    for e in eventos:
        for ax in (a1, a2):
            ax.axvline(int(e["n"]), color="grey", ls="--", lw=1)
        a1.annotate("troca da função", (int(e["n"]), float(e["custo_medio"])), xytext=(8, 0),
                    textcoords="offset points", fontsize=8, color="grey")
    a1.set_ylabel("sondagens por inserção (média do bloco)")
    a2.set_ylabel("µs por inserção (média do bloco)")
    for ax in (a1, a2):
        ax.set_xlabel("chaves na tabela")
        ax.grid(alpha=0.3)
        ax.legend(fontsize=8)
    fig.suptitle("Encadeamento exterior: função boa, função ruim e troca automática", fontsize=10)
    fig.tight_layout()
    _salva(fig, plt, "f3_degradacao.png")


def f4_dedup():
    plt = _plt()
    linhas = le_csv_resultados("e4_dedup_hash_x_ordenacao.csv")
    n = [int(l["registros"]) for l in linhas]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.5, 4.0), dpi=150)
    a1.plot(n, [float(l["hash_sondagens_por_registro"]) for l in linhas], "-o", ms=4, label="hash: sondagens")
    a1.plot(n, [float(l["ordenacao_comparacoes_por_registro"]) for l in linhas], "-s", ms=4,
            label="merge sort: comparações")
    a1.set_ylabel("operações por registro")
    a2.plot(n, [float(l["hash_ms"]) * 1000 / int(l["registros"]) for l in linhas], "-o", ms=4, label="hash")
    a2.plot(n, [float(l["ordenacao_ms"]) * 1000 / int(l["registros"]) for l in linhas], "-s", ms=4,
            label="merge sort")
    a2.set_ylabel("µs por registro")
    for ax in (a1, a2):
        ax.set_xscale("log")
        ax.set_xlabel("registros (escala log)")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=8)
    fig.suptitle("Deduplicação: custo por registro constante (hash) × crescendo com log n (ordenação)",
                 fontsize=10)
    fig.tight_layout()
    _salva(fig, plt, "f4_dedup_hash_x_ordenacao.png")


def _salva(fig, plt, nome):
    os.makedirs(FIGS, exist_ok=True)
    fig.savefig(os.path.join(FIGS, nome))
    plt.close(fig)


def gera_todas():
    for f in (f1_funcoes_x_metodos, f2_custo_x_carga, f3_degradacao, f4_dedup):
        f()
    return sorted(os.listdir(FIGS))
