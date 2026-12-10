import csv
import argparse
import json
from time import perf_counter
from external_merge_sort import external_merge_sort


# Execução pelo terminal
# Este bloco roda quando o arquivo é chamado com python3 main.py.
if __name__ == '__main__':
    # Arquivo de entrada
    # Recebe o caminho do CSV que será ordenado.
    p = argparse.ArgumentParser(description='MergeSort externo de CSV')
    p.add_argument('source')

    # Seleção da coluna de ordenação
    # Exige uma das duas opções: nome da coluna ou índice começando em zero.
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--column')
    g.add_argument('--index', type=int, help='Índice de base zero')

    # Opções de ordenação
    # Define o sentido, o tipo da chave, o orçamento estimado do buffer e a saída.
    p.add_argument('--order', choices=['asc', 'desc'], default='asc')
    p.add_argument('--key-type', choices=['int', 'decimal', 'text'], default='int')
    p.add_argument('--buffer-bytes', type=int, default=1048576)
    p.add_argument('--output')
    a = p.parse_args()

    # Execução e medição da ordenação
    # Inicia o cronômetro e passa as opções ao MergeSort externo.
    t = perf_counter()
    try:
        stats = external_merge_sort(
            a.source,
            a.column if a.column is not None else a.index,
            a.order,
            output=a.output,
            buffer_bytes=a.buffer_bytes,
            key_type=a.key_type,
        )
    except (OSError, ValueError, ArithmeticError, csv.Error) as e:
        # Tratamento de erros
        # Exibe a mensagem no terminal e encerra com código de saída 1.
        p.exit(1, f'Erro: {e}\n')

    # Exibição das métricas
    # Acrescenta o tempo decorrido e imprime as estatísticas em JSON.
    stats['seconds'] = perf_counter() - t
    print(json.dumps(stats, indent=2))
