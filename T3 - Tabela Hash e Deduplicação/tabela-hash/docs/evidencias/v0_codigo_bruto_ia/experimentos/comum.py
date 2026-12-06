"""Utilidades comuns aos experimentos: caminhos, chaves do dataset e gravação de resultados."""
import csv
import os
import platform
import sys
import time
from typing import Dict, List, Sequence

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(RAIZ, "docs", "evidencias")
FIGS = os.path.join(RAIZ, "docs", "figuras")
DATASET = os.path.join(RAIZ, "dados", "alunos.csv")
GABARITO = os.path.join(RAIZ, "dados", "alunos_gabarito.json")


def ambiente() -> str:
    return (f"Python {platform.python_version()} ({platform.python_implementation()}), "
            f"{platform.system()} {platform.release()}, {platform.machine()}")


def garante_dataset() -> None:
    if not os.path.exists(DATASET):
        from dados.gerar_dataset import grava
        grava()


def dres_unicos(limite: int = None) -> List[int]:
    """DREs distintos do dataset, na ordem em que aparecem (chaves inteiras dos experimentos)."""
    garante_dataset()
    vistos, dres = set(), []
    with open(DATASET, encoding="utf-8", newline="") as f:
        leitor = csv.reader(f)
        next(leitor)
        for linha in leitor:
            dre = int(linha[0])
            if dre not in vistos:
                vistos.add(dre)
                dres.append(dre)
                if limite and len(dres) == limite:
                    break
    return dres


def grava_csv(nome: str, linhas: Sequence[Dict], campos: Sequence[str] = None) -> str:
    os.makedirs(EVID, exist_ok=True)
    caminho = os.path.join(EVID, nome)
    campos = list(campos or linhas[0].keys())
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, campos, lineterminator="\n")
        w.writeheader()
        for linha in linhas:
            w.writerow({c: (f"{v:.4f}" if isinstance(v, float) else v) for c, v in linha.items()})
    return caminho


def grava_texto(nome: str, texto: str) -> str:
    os.makedirs(EVID, exist_ok=True)
    caminho = os.path.join(EVID, nome)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto.rstrip("\n") + "\n")
    return caminho


def le_csv_resultados(nome: str) -> List[Dict[str, str]]:
    with open(os.path.join(EVID, nome), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def tabela_texto(linhas: Sequence[Dict], campos: Sequence[str]) -> str:
    """Tabela alinhada em texto puro (para os arquivos .txt de evidência)."""
    fmt = [[c] + [(f"{l[c]:.3f}" if isinstance(l[c], float) else str(l[c])) for l in linhas] for c in campos]
    larguras = [max(len(v) for v in col) for col in fmt]
    linhas_txt = []
    for i in range(len(linhas) + 1):
        linhas_txt.append("  ".join(fmt[j][i].rjust(larguras[j]) if i else fmt[j][i].ljust(larguras[j])
                                    for j in range(len(campos))))
        if i == 0:
            linhas_txt.append("  ".join("-" * w for w in larguras))
    return "\n".join(linhas_txt)


class Cronometro:
    def __enter__(self):
        self.inicio = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.segundos = time.perf_counter() - self.inicio


def progresso(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)
