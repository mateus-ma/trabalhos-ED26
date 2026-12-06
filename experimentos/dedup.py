"""E4 e E5: deduplicação.

E4 - escala: hash (O(n)) × ordenação com merge sort (O(n log n)), em datasets
sintéticos de tamanhos crescentes. A medida principal é o número de
operações por registro (sondagens na tabela; comparações na ordenação), que
não depende da máquina; o tempo é registrado como complemento, medido com o
coletor de lixo desligado (como faz o ``timeit``): com ele ligado, as coletas
completas crescem com o número de objetos vivos e mascaram o custo da tabela.
As duas soluções devem produzir exatamente os mesmos registros.

E5 - o dataset da entrega (``dados/alunos.csv``) deduplicado com cada método
de colisão; o resultado é conferido com o gabarito do gerador.
"""
import gc
import json

from aplicacoes.deduplicacao import (Deduplicador, deduplica_arquivo, deduplica_por_ordenacao,
                                     escreve_csv)
from dados.gerar_dataset import CABECALHO, gera
from hashing import Universal

from .comum import (DATASET, GABARITO, RAIZ, Cronometro, ambiente, garante_dataset, grava_csv,
                    grava_texto, progresso, tabela_texto)

TAMANHOS = [1_000, 2_000, 5_000, 10_000, 20_000, 50_000, 100_000, 200_000]
SEMENTE = 2026     # função universal sorteada com semente fixa: resultados reproduzíveis
METODOS = ["exterior", "interior", "linear", "quadratica", "duplo", "baldes"]
SAIDA_DEDUP = "saida/alunos_sem_duplicatas.csv"


def escala(tamanhos=TAMANHOS):
    linhas = []
    for unicos in tamanhos:
        registros, _ = gera(unicos=unicos, semente=unicos)
        dedup = Deduplicador(funcao=Universal(semente=SEMENTE))
        gc.collect()
        gc.disable()
        try:
            with Cronometro() as ch:
                r = dedup.processa(CABECALHO, registros, n_estimado=len(registros))
            with Cronometro() as co:
                unicos_ord, comparacoes = deduplica_por_ordenacao(registros, dedup.funcao_chave(CABECALHO))
        finally:
            gc.enable()
        if [list(x) for x in unicos_ord] != r.unicos:
            raise AssertionError(f"hash e ordenação discordam para n={len(registros)}")
        n = len(registros)
        linhas.append({"registros": n, "unicos": r.n_unicos,
                       "hash_sondagens_por_registro": r.estatisticas.sondagens_insercao / n,
                       "ordenacao_comparacoes_por_registro": comparacoes / n,
                       "hash_ms": ch.segundos * 1000, "ordenacao_ms": co.segundos * 1000})
        progresso(f"  E4: n={n} concluído")
    campos = list(linhas[0].keys())
    grava_csv("e4_dedup_hash_x_ordenacao.csv", linhas, campos)
    grava_texto("e4_dedup_hash_x_ordenacao.txt",
                "E4 - deduplicação: tabela hash (encadeamento exterior, função universal) x merge sort\n"
                "Datasets sintéticos (dados/gerar_dataset.gera), 25% de linhas duplicadas; "
                "resultados conferidos (iguais); tempos com o coletor de lixo desligado\n" f"{ambiente()}\n\n" + tabela_texto(linhas, campos))
    return linhas


def dataset_da_entrega():
    garante_dataset()
    with open(GABARITO, encoding="utf-8") as f:
        gabarito = json.load(f)
    linhas = []
    for metodo in METODOS:
        with Cronometro() as c:
            r = deduplica_arquivo(DATASET, None, metodo=metodo, funcao=Universal(semente=SEMENTE))
        s = r.estatisticas
        linhas.append({"metodo": metodo, "lidos": r.lidos, "unicos": r.n_unicos,
                       "duplicatas": r.n_duplicatas, "confere_gabarito": r.n_unicos == gabarito["unicos"]
                       and r.n_duplicatas == gabarito["duplicatas"],
                       "sondagens_por_insercao": s.media_sondagens_insercao,
                       "redimensionamentos": s.redimensionamentos, "trocas_de_funcao": s.trocas_de_funcao,
                       "tempo_ms": c.segundos * 1000})
        if metodo == "exterior":
            escreve_csv(f"{RAIZ}/{SAIDA_DEDUP}", r.cabecalho, r.unicos)
            exemplos = r.duplicatas[:5]
    por_dre = deduplica_arquivo(DATASET, None, colunas=["dre"], funcao=Universal(semente=SEMENTE))
    campos = list(linhas[0].keys())
    grava_csv("e5_dedup_dataset.csv", linhas, campos)
    grava_texto("e5_dedup_dataset.txt",
                f"E5 - deduplicação de dados/alunos.csv com cada método de colisão (função universal)\n"
                f"Gabarito: {json.dumps(gabarito, ensure_ascii=False)}\n"
                f"Chave = registro inteiro normalizado. Com a chave só 'dre': {por_dre.n_unicos} únicos, "
                f"{por_dre.n_duplicatas} duplicatas.\n"
                f"Saída (exterior): {SAIDA_DEDUP}\n"
                f"Exemplos (linha duplicada, linha da 1ª ocorrência, contando a partir de 0 sem o cabeçalho): "
                f"{exemplos}\n{ambiente()}\n\n" + tabela_texto(linhas, campos))
    if not all(l["confere_gabarito"] for l in linhas):
        raise AssertionError("a deduplicação não confere com o gabarito")
    progresso("  E5: dataset da entrega concluído")
    return linhas
