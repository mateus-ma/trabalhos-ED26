"""Eliminação de duplicatas em datasets (.csv) com tabela hash, em O(n).

Uso (na raiz do repositório)::

    python -m aplicacoes.deduplicacao dados/alunos.csv saida/alunos_sem_duplicatas.csv
    python -m aplicacoes.deduplicacao dados/alunos.csv saida.csv --colunas dre --metodo linear

**Ideia (sugestão do enunciado).** Cada registro é inserido na tabela hash com
``se_existir="ignora"``. A rotina de colisão compara a chave nova com as
chaves já guardadas nas posições examinadas: se encontra uma **igual**, é uma
duplicata (o registro é descartado e anotado); se as chaves são diferentes, é
uma colisão comum e é resolvida pelo método da tabela. Ao final, a tabela
contém exatamente o conjunto sem duplicatas, e a saída preserva a ordem da
primeira ocorrência de cada registro.

**Chave de deduplicação.** Por padrão, o registro inteiro (todas as colunas),
com o texto normalizado: espaços extras removidos e maiúsculas/minúsculas
ignoradas. ``colunas=["dre"]`` usa só o DRE (mantém o primeiro registro de
cada aluno).

Para comparação, ``deduplica_por_ordenacao`` resolve o mesmo problema
ordenando (merge sort, O(n log n)) e eliminando vizinhos iguais.
"""
import argparse
import csv
import os
import sys
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable, List, Optional, Sequence, Tuple

from hashing import PoliticaRehash, cria_tabela
from hashing.base import Estatisticas, Evento, TabelaHash
from hashing.funcoes import FuncaoHash, por_nome


def normaliza(valor: str) -> str:
    """Texto sem espaços extras e sem diferença de maiúsculas/minúsculas."""
    return " ".join(valor.split()).casefold()


@dataclass
class ResultadoDeduplicacao:
    cabecalho: List[str]
    unicos: List[List[str]]                          # registros mantidos, na ordem original
    duplicatas: List[Tuple[int, int]] = field(default_factory=list)   # (linha, linha da 1ª ocorrência)
    lidos: int = 0
    estatisticas: Optional[Estatisticas] = None
    eventos: List[Evento] = field(default_factory=list)
    tabela: Optional[TabelaHash] = None

    @property
    def n_unicos(self) -> int:
        return len(self.unicos)

    @property
    def n_duplicatas(self) -> int:
        return len(self.duplicatas)


class Deduplicador:
    """Deduplica registros (listas de strings) com uma tabela hash.

    * ``colunas``: nomes (ou índices) das colunas que formam a chave; ``None`` = todas;
    * ``metodo``: método de colisão (``exterior``, ``interior``, ``linear``, ``quadratica``,
      ``duplo``, ``baldes``); ``funcao``: nome ou instância de ``FuncaoHash``;
    * ``politica``: ``PoliticaRehash`` (padrão: troca a função se o custo médio passar de 8).
    """

    def __init__(self, colunas: Optional[Sequence] = None, metodo: str = "exterior",
                 funcao: Any = "universal", capacidade: Optional[int] = None,
                 politica: Optional[PoliticaRehash] = None, normalizar: bool = True) -> None:
        self.colunas = list(colunas) if colunas is not None else None
        self.metodo = metodo
        self.funcao = funcao
        self.capacidade = capacidade
        self.politica = politica if politica is not None else PoliticaRehash(custo_max=8)
        self.normalizar = normalizar

    def _indices(self, cabecalho: Sequence[str]) -> Optional[List[int]]:
        if self.colunas is None:
            return None
        indices = []
        for c in self.colunas:
            if isinstance(c, int):
                indices.append(c)
            elif c in cabecalho:
                indices.append(list(cabecalho).index(c))
            else:
                raise ValueError(f"coluna {c!r} não existe; colunas: {list(cabecalho)}")
        return indices

    def funcao_chave(self, cabecalho: Sequence[str]) -> Callable[[Sequence[str]], Tuple[str, ...]]:
        indices = self._indices(cabecalho)
        trata = normaliza if self.normalizar else (lambda v: v)

        def chave(registro: Sequence[str]) -> Tuple[str, ...]:
            campos = registro if indices is None else [registro[i] for i in indices]
            return tuple(trata(v) for v in campos)
        return chave

    def _nova_tabela(self, n_estimado: int) -> TabelaHash:
        funcao = por_nome(self.funcao) if isinstance(self.funcao, str) else self.funcao
        capacidade = self.capacidade or max(11, int(n_estimado / 0.7))
        return cria_tabela(self.metodo, capacidade=capacidade, funcao=funcao, politica=self.politica)

    def processa(self, cabecalho: Sequence[str], registros: Iterable[Sequence[str]],
                 n_estimado: int = 1024) -> ResultadoDeduplicacao:
        chave_de = self.funcao_chave(cabecalho)
        tabela = self._nova_tabela(n_estimado)
        resultado = ResultadoDeduplicacao(list(cabecalho), [], tabela=tabela)
        linha_atual = [0]

        def ao_duplicar(entrada, chave, dado):        # chamada pela rotina de colisão
            resultado.duplicatas.append((linha_atual[0], entrada.dado[0]))

        tabela.ao_duplicar = ao_duplicar
        for i, registro in enumerate(registros):
            linha_atual[0] = i
            if len(registro) != len(cabecalho):
                raise ValueError(f"registro {i} tem {len(registro)} campos; o cabeçalho tem {len(cabecalho)}")
            copia = list(registro)                     # um só objeto: na tabela e na saída
            if tabela.insere(chave_de(registro), (i, copia), se_existir="ignora"):
                resultado.unicos.append(copia)
            resultado.lidos += 1
        resultado.estatisticas = tabela.stats
        resultado.eventos = tabela.eventos
        return resultado


# -------------------------------------------------------------- arquivos CSV
def le_csv(caminho: str, encoding: str = "utf-8") -> Tuple[List[str], List[List[str]]]:
    with open(caminho, encoding=encoding, newline="") as f:
        leitor = csv.reader(f)
        try:
            cabecalho = next(leitor)
        except StopIteration:
            raise ValueError(f"{caminho}: arquivo vazio") from None
        return cabecalho, [linha for linha in leitor if linha]


def escreve_csv(caminho: str, cabecalho: Sequence[str], linhas: Iterable[Sequence[str]],
                encoding: str = "utf-8") -> None:
    pasta = os.path.dirname(caminho)
    if pasta:
        os.makedirs(pasta, exist_ok=True)
    with open(caminho, "w", encoding=encoding, newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cabecalho)
        w.writerows(linhas)


def deduplica_arquivo(entrada: str, saida: Optional[str] = None, **opcoes) -> ResultadoDeduplicacao:
    cabecalho, linhas = le_csv(entrada)
    resultado = Deduplicador(**opcoes).processa(cabecalho, linhas, n_estimado=len(linhas))
    if saida:
        escreve_csv(saida, resultado.cabecalho, resultado.unicos)
    return resultado


# -------------------------------------------------------------- comparação: ordenação
def merge_sort(itens: List[Any]) -> Tuple[List[Any], int]:
    """Merge sort iterativo (de baixo para cima). Devolve (lista ordenada, comparações)."""
    a = list(itens)
    n = len(a)
    comparacoes = 0
    largura = 1
    aux = [None] * n
    while largura < n:
        for ini in range(0, n, 2 * largura):
            meio, fim = min(ini + largura, n), min(ini + 2 * largura, n)
            i, j, k = ini, meio, ini
            while i < meio and j < fim:
                comparacoes += 1
                if a[j] < a[i]:
                    aux[k] = a[j]
                    j += 1
                else:
                    aux[k] = a[i]
                    i += 1
                k += 1
            aux[k:fim] = a[i:meio] if i < meio else a[j:fim]
        a, aux = aux, a
        largura *= 2
    return a, comparacoes


def deduplica_por_ordenacao(registros: Sequence[Sequence[str]], chave: Callable
                            ) -> Tuple[List[Sequence[str]], int]:
    """Solução por ordenação, O(n log n): ordena (chave, posição) e mantém a 1ª de cada chave.

    Devolve os registros únicos na ordem original e o número de comparações.
    """
    pares, comparacoes = merge_sort([(chave(r), i) for i, r in enumerate(registros)])
    manter = [False] * len(registros)
    anterior = object()
    for c, i in pares:
        comparacoes += 1
        if c != anterior:
            manter[i] = True
            anterior = c
    return [r for r, m in zip(registros, manter) if m], comparacoes


# -------------------------------------------------------------- linha de comando
def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Remove registros duplicados de um CSV com tabela hash.")
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--colunas", nargs="+", help="colunas da chave (padrão: todas)")
    ap.add_argument("--metodo", default="exterior",
                    choices=["exterior", "interior", "linear", "quadratica", "duplo", "baldes"])
    ap.add_argument("--funcao", default="universal",
                    choices=["divisao", "multiplicacao", "dobra", "meio_quadrado", "extracao", "raiz",
                             "universal"])
    ap.add_argument("--sem-normalizar", action="store_true", help="compara o texto exatamente como está")
    args = ap.parse_args(argv)
    r = deduplica_arquivo(args.entrada, args.saida, colunas=args.colunas, metodo=args.metodo,
                          funcao=args.funcao, normalizar=not args.sem_normalizar)
    s = r.estatisticas
    print(f"{r.lidos} registros lidos, {r.n_unicos} únicos, {r.n_duplicatas} duplicatas removidas")
    print(f"tabela: {r.tabela!r}")
    print(f"sondagens por inserção: {s.media_sondagens_insercao:.3f}; colisões (chaves diferentes): "
          f"{s.colisoes}; redimensionamentos: {s.redimensionamentos}; trocas de função: {s.trocas_de_funcao}")
    print(f"gravado: {args.saida}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
