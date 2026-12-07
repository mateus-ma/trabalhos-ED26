"""E2: custo de busca × fator de carga, comparado com as fórmulas de Knuth.

Função universal (semente fixa), sem rehash. Fórmulas (busca bem-sucedida,
número esperado de posições examinadas):

* linear:      ½ (1 + 1/(1 − α))
* quadrática:  1 − ln(1 − α) − α/2
* duplo hash:  (1/α) ln(1/(1 − α))           (hash uniforme)
* exterior:    1 + α/2
* interior:    1 + (e^{2α} − 1 − 2α)/(8α) + α/4   (sem porão; o nosso tem ~16%)
"""
import math

from hashing import Universal

from .comum import ambiente, dres_unicos, grava_csv, grava_texto, progresso, tabela_texto
from .funcoes_metodos import METODOS, nova_tabela

ALFAS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95]


def teorico(metodo: str, a: float):
    if metodo == "linear":
        return 0.5 * (1 + 1 / (1 - a))
    if metodo == "quadratica":
        return 1 - math.log(1 - a) - a / 2
    if metodo == "duplo":
        return (1 / a) * math.log(1 / (1 - a))
    if metodo == "exterior":
        return 1 + a / 2
    if metodo == "interior":
        return 1 + (math.exp(2 * a) - 1 - 2 * a) / (8 * a) + a / 4
    return None


def executa(n: int = 10_000):
    chaves = dres_unicos(n)
    linhas = []
    for metodo in METODOS:
        for a in ALFAS:
            if metodo == "quadratica" and a > 0.5:
                continue                     # sem garantia de posição livre acima de 1/2
            tabela = nova_tabela(metodo, Universal(semente=11), len(chaves), a)
            for dre in chaves:
                tabela.insere(dre, None)
            t = teorico(metodo, tabela.fator_carga)
            linhas.append({"metodo": metodo, "alfa_alvo": a, "carga": round(tabela.fator_carga, 4),
                           "sondagens_busca": tabela.custo_medio_busca(),
                           "teorico": t if t is not None else "",
                           "pior_busca": tabela.maior_custo_busca()})
        progresso(f"  E2: {metodo} concluído")
    campos = ["metodo", "alfa_alvo", "carga", "sondagens_busca", "teorico", "pior_busca"]
    grava_csv("e2_custo_x_carga.csv", linhas, campos)
    grava_texto("e2_custo_x_carga.txt",
                f"E2 - custo médio de busca bem-sucedida x fator de carga (função universal)\n"
                f"Chaves: {len(chaves)} DREs; baldes de 4 posições; teórico: fórmulas de Knuth\n"
                f"{ambiente()}\n\n" + tabela_texto(linhas, campos))
    return linhas
