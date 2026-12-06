"""Gera ``dados/alunos.csv``: dataset SINTÉTICO de alunos com duplicatas conhecidas.

Uso (na raiz do repositório):  python -m dados.gerar_dataset [--unicos N] [--semente S]

Todos os nomes e DREs são fictícios, sorteados com semente fixa (o arquivo é
sempre o mesmo). Os DREs começam com 9 ("9" + ano + 6 dígitos), formato que
não existe nos DREs reais, que começam com 1: nenhum coincide com o de um aluno de verdade.
Nomes e sobrenomes dos integrantes do grupo não estão nas listas de sorteio. Colunas: ``dre, nome, curso, ano_ingresso, cr``.

Duplicatas inseridas (cerca de 20% das linhas, embaralhadas):
* **exatas**: cópia idêntica de um registro;
* **de formatação**: cópia com espaços extras e maiúsculas/minúsculas trocadas
  em ``nome``/``curso`` (a deduplicação normaliza o texto e as reconhece).

O gabarito (quantos registros únicos e quantas duplicatas de cada tipo) vai
para ``dados/alunos_gabarito.json`` e é usado para conferir a deduplicação.
"""
import argparse
import csv
import json
import os
import random
from typing import Dict, List, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PADRAO = os.path.join(RAIZ, "dados", "alunos.csv")
GABARITO_PADRAO = os.path.join(RAIZ, "dados", "alunos_gabarito.json")
CABECALHO = ["dre", "nome", "curso", "ano_ingresso", "cr"]

PRENOMES = ["Ana", "Bruno", "Carla", "Daniel", "Eduarda", "Felipe", "Gabriela", "Heitor", "Isabela",
            "João", "Larissa", "Lucas", "Mariana", "Murilo", "Natália", "Otávio", "Paula", "Rafael",
            "Sofia", "Thiago", "Valentina", "Vinícius", "Yasmin", "Arthur", "Beatriz", "Caio",
            "Débora", "Enzo", "Fernanda", "Gustavo", "Helena", "Igor", "Júlia", "Leonardo", "Lívia",
            "Miguel", "Nicole", "Pedro", "Renata", "Samuel"]
SOBRENOMES = ["Barros", "Campos", "Oliveira", "Duarte", "Rodrigues", "Ferreira", "Alves", "Pereira",
              "Lima", "Gomes", "Farias", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes",
              "Soares", "Medeiros", "Vieira", "Barbosa", "Rocha", "Dias", "Nascimento", "Andrade",
              "Moreira", "Nunes", "Marques", "Pacheco", "Mendes", "Freitas", "Cardoso", "Ramos",
              "Quintela", "Santana", "Teixeira", "Moura", "Correia", "Pinto", "Araújo", "Monteiro"]
CURSOS = ["Matemática Aplicada", "Ciência da Computação", "Estatística", "Ciências Atuariais",
          "Engenharia de Computação", "Física", "Química", "Engenharia Elétrica",
          "Ciência de Dados", "Matemática"]


def _registro(rng: random.Random, dres_usados: set) -> List[str]:
    ano = rng.randint(2016, 2025)
    while True:
        dre = int(f"9{ano % 100:02d}{rng.randrange(10 ** 6):06d}")
        if dre not in dres_usados:
            dres_usados.add(dre)
            break
    nome = f"{rng.choice(PRENOMES)} {rng.choice(SOBRENOMES)} {rng.choice(SOBRENOMES)}"
    return [str(dre), nome, rng.choice(CURSOS), str(ano), f"{rng.uniform(4, 10):.1f}"]


def _variacao_de_formatacao(rng: random.Random, registro: List[str]) -> List[str]:
    copia = list(registro)
    nome = copia[1].upper() if rng.random() < 0.5 else copia[1].lower()
    copia[1] = "  " + nome.replace(" ", "   ", 1) + " "
    copia[2] = copia[2].lower() + "  "
    return copia


def gera(unicos: int = 20_000, frac_duplicatas: float = 0.25, semente: int = 2026
         ) -> Tuple[List[List[str]], Dict[str, int]]:
    """Linhas do dataset (sem cabeçalho) e o gabarito."""
    rng = random.Random(semente)
    dres: set = set()
    base = [_registro(rng, dres) for _ in range(unicos)]
    linhas = list(base)
    exatas = formatacao = 0
    for _ in range(int(unicos * frac_duplicatas)):
        original = rng.choice(base)
        if rng.random() < 0.6:
            linhas.append(list(original))
            exatas += 1
        else:
            linhas.append(_variacao_de_formatacao(rng, original))
            formatacao += 1
    rng.shuffle(linhas)
    gabarito = {"registros": len(linhas), "unicos": unicos, "duplicatas": exatas + formatacao,
                "duplicatas_exatas": exatas, "duplicatas_de_formatacao": formatacao, "semente": semente}
    return linhas, gabarito


def grava(caminho: str = CSV_PADRAO, gabarito_caminho: str = GABARITO_PADRAO, **parametros) -> Dict[str, int]:
    linhas, gabarito = gera(**parametros)
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(CABECALHO)
        w.writerows(linhas)
    with open(gabarito_caminho, "w", encoding="utf-8", newline="\n") as f:
        json.dump(gabarito, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return gabarito


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--unicos", type=int, default=20_000)
    ap.add_argument("--semente", type=int, default=2026)
    args = ap.parse_args()
    g = grava(unicos=args.unicos, semente=args.semente)
    print(f"{CSV_PADRAO}: {g['registros']} linhas, {g['unicos']} únicas, {g['duplicatas']} duplicatas "
          f"({g['duplicatas_exatas']} exatas, {g['duplicatas_de_formatacao']} de formatação)")


if __name__ == "__main__":
    main()
