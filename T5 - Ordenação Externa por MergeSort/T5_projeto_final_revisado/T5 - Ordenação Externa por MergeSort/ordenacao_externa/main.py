import csv
import argparse
import json
from time import perf_counter
from external_merge_sort import external_merge_sort

if __name__ == '__main__':
    p = argparse.ArgumentParser(description='MergeSort externo de CSV')
    p.add_argument('source')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--column')
    g.add_argument('--index', type=int, help='Índice de base zero')
    p.add_argument('--order', choices=['asc','desc'], default='asc')
    p.add_argument('--key-type', choices=['int','decimal','text'], default='int')
    p.add_argument('--buffer-bytes', type=int, default=1048576)
    p.add_argument('--output')
    a = p.parse_args()
    t = perf_counter()
    try:
        stats = external_merge_sort(a.source, a.column if a.column is not None else a.index, a.order, output=a.output, buffer_bytes=a.buffer_bytes, key_type=a.key_type)
    except (OSError, ValueError, ArithmeticError, csv.Error) as e:
        p.exit(1, f'Erro: {e}\n')
    stats['seconds'] = perf_counter()-t
    print(json.dumps(stats, indent=2))
