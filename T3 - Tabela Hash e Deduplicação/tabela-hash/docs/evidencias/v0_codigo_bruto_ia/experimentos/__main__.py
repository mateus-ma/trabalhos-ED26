"""Executa os experimentos:  python -m experimentos [e1 e2 e3 e4 e5 figuras]   (sem argumentos: todos)."""
import sys

from . import carga, dedup, degradacao, figuras, funcoes_metodos
from .comum import progresso

EXPERIMENTOS = {
    "e1": funcoes_metodos.executa,
    "e2": carga.executa,
    "e3": degradacao.executa,
    "e4": dedup.escala,
    "e5": dedup.dataset_da_entrega,
    "figuras": figuras.gera_todas,
}


def main(argv=None) -> int:
    nomes = (argv if argv is not None else sys.argv[1:]) or list(EXPERIMENTOS)
    for nome in nomes:
        if nome not in EXPERIMENTOS:
            progresso(f"experimento desconhecido: {nome}; opções: {', '.join(EXPERIMENTOS)}")
            return 2
        progresso(f"{nome}...")
        EXPERIMENTOS[nome]()
    return 0


if __name__ == "__main__":
    sys.exit(main())
