"""E1: cada função de hash × cada método de colisão, com os DREs do dataset.

Tamanho fixo (sem rehash), fator de carga ``ALFA`` para todos os métodos.
Mede: colisões por inserção, sondagens médias de uma busca bem-sucedida, a
pior busca e o tempo para inserir todas as chaves.
"""
from hashing import FUNCOES, cria_tabela, por_nome, proximo_primo
from hashing.encadeamento import TabelaEncadeamentoInterior

from .comum import Cronometro, ambiente, dres_unicos, grava_csv, grava_texto, progresso, tabela_texto

ALFA = 0.5                  # carga comum (permite a sondagem quadrática sem falhas)
TAMANHO_BALDE = 4
METODOS = ["linear", "quadratica", "duplo", "exterior", "interior", "baldes"]


def capacidade_para(metodo: str, n: int, alfa: float) -> int:
    """Número de endereços m para que a carga (n / capacidade total) seja ``alfa``."""
    if metodo == "baldes":
        return proximo_primo(int(n / (alfa * TAMANHO_BALDE)) + 1)
    if metodo == "interior":
        return proximo_primo(int(n / (alfa * (1 + TabelaEncadeamentoInterior.FRACAO_PORAO))) + 1)
    return proximo_primo(int(n / alfa) + 1)


def nova_tabela(metodo: str, funcao, n: int, alfa: float):
    extras = {"tamanho_balde": TAMANHO_BALDE} if metodo == "baldes" else {}
    return cria_tabela(metodo, capacidade=capacidade_para(metodo, n, alfa), funcao=funcao,
                       redimensiona=False, **extras)


def executa(n: int = None):
    chaves = dres_unicos(n)
    linhas = []
    for nome_funcao in FUNCOES:
        for metodo in METODOS:
            funcao = por_nome(nome_funcao, semente=7) if nome_funcao == "universal" else por_nome(nome_funcao)
            tabela = nova_tabela(metodo, funcao, len(chaves), ALFA)
            with Cronometro() as c:
                for dre in chaves:
                    tabela.insere(dre, None)
            linhas.append({
                "funcao": nome_funcao, "metodo": metodo, "n": len(chaves), "m": tabela.m,
                "carga": round(tabela.fator_carga, 3),
                "colisoes_por_insercao": tabela.stats.colisoes / len(chaves),
                "sondagens_busca": tabela.custo_medio_busca(),
                "pior_busca": tabela.maior_custo_busca(),
                "tempo_ms": c.segundos * 1000,
            })
        progresso(f"  E1: {nome_funcao} concluída")
    campos = ["funcao", "metodo", "n", "m", "carga", "colisoes_por_insercao", "sondagens_busca",
              "pior_busca", "tempo_ms"]
    grava_csv("e1_funcoes_x_metodos.csv", linhas, campos)
    grava_texto("e1_funcoes_x_metodos.txt",
                f"E1 - funções de hash x métodos de colisão (carga {ALFA}, sem rehash)\n"
                f"Chaves: {len(chaves)} DREs distintos de dados/alunos.csv\n{ambiente()}\n\n"
                + tabela_texto(linhas, campos))
    return linhas
