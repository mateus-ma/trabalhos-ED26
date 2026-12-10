"""Gera registros fictícios, com DRE único e ordem reproduzível."""
import argparse
import csv
import random
from pathlib import Path


# Geração do dataset fictício de alunos
# Cria o arquivo CSV e devolve seu tamanho em bytes.
def generate(path, count=100000, seed=42):
    # Gerador de DRE
    # Cria DREs únicos em sequência e os embaralha com uma semente reproduzível.
    rng = random.Random(seed)
    ids = list(range(100000000, 100000000 + count))
    rng.shuffle(ids)

    # Preparação do arquivo CSV
    # Cria a pasta de destino, se necessário, e abre o arquivo em UTF-8.
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        # Escrita do cabeçalho e dos registros
        # Grava um aluno fictício por DRE, com nome, curso e nota.
        w = csv.writer(f)
        w.writerow(['DRE', 'Nome', 'Curso', 'Nota'])
        for dre in ids:
            w.writerow([
                dre,
                f'Aluno fictício {dre}',
                rng.choice(['Engenharia', 'Matemática', 'Computação']),
                f'{rng.uniform(0, 10):.2f}',
            ])

    return path.stat().st_size


# Execução do gerador pelo terminal
# Lê o caminho de saída, a quantidade de alunos e a semente.
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output', default='data/dataset.csv')
    p.add_argument('--count', type=int, default=100000)
    p.add_argument('--seed', type=int, default=42)
    a = p.parse_args()
    if a.count < 0:
        p.error('count deve ser não negativo')
    print(f'CSV gerado: {generate(a.output, a.count, a.seed)} bytes')
