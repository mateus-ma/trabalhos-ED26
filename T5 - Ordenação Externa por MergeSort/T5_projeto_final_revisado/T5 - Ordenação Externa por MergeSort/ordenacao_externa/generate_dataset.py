"""Gera registros fictícios, com DRE único e ordem reproduzível."""
import argparse
import csv
import random
from pathlib import Path

""" Geração do dataset fictício de alunos. Cria o CSV e devolve o tamanho do arquivo em bytes."""
def generate(path, count=100000, seed=42):
    rng = random.Random(seed)
    ids = list(range(100000000, 100000000 + count))
    rng.shuffle(ids)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(['DRE', 'Nome', 'Curso', 'Nota'])
        for dre in ids:
            w.writerow([dre, f'Aluno fictício {dre}', rng.choice(['Engenharia', 'Matemática', 'Computação']), f'{rng.uniform(0,10):.2f}'])
    return path.stat().st_size

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', default='data/dataset.csv')
    p.add_argument('--count', type=int, default=100000)
    p.add_argument('--seed', type=int, default=42)
    a = p.parse_args()
    if a.count < 0:
        p.error('count deve ser não negativo')
    print(f'CSV gerado: {generate(a.output, a.count, a.seed)} bytes')
