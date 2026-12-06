"""Lista invertida (índice remissivo) de um texto.

Estrutura pedida no enunciado: uma **lista encadeada simples de palavras**
em que cada nó guarda a referência a uma **lista encadeada simples de
ocorrências** ``(linha, posição na linha)``. Linhas e posições começam em 1.
"""
import re
import unicodedata
from typing import Dict, List, NamedTuple, Optional

from estruturas import ListaEncadeadaSimples

_PALAVRA = re.compile(r"[^\W_]+", re.UNICODE)


def normaliza(palavra: str) -> str:
    """Forma canônica da palavra: NFC e minúsculas (``casefold``)."""
    return unicodedata.normalize("NFC", palavra).casefold()


class Ocorrencia(NamedTuple):
    linha: int
    posicao: int


class EntradaDoIndice:
    """Dado da lista de palavras: a palavra e sua lista de ocorrências."""

    def __init__(self, palavra: str) -> None:
        self.palavra = palavra
        self.ocorrencias = ListaEncadeadaSimples()

    @property
    def chave(self) -> str:
        return self.palavra

    def __repr__(self) -> str:
        return f"{self.palavra}: {[tuple(o) for o in self.ocorrencias]}"


class ListaInvertida:
    """Índice palavra → posições, sobre listas encadeadas simples.

    ``usar_hash=True`` acrescenta um dicionário auxiliar palavra→entrada que
    elimina a busca linear O(V) por palavra durante a indexação (melhoria
    discutida no relatório); o comportamento observável é idêntico.
    """

    def __init__(self, *, usar_hash: bool = False) -> None:
        self._palavras = ListaEncadeadaSimples()
        self._hash: Optional[Dict[str, EntradaDoIndice]] = {} if usar_hash else None

    def __len__(self) -> int:
        """Número de palavras distintas."""
        return len(self._palavras)

    def __contains__(self, palavra: str) -> bool:
        return self._entrada(normaliza(palavra)) is not None

    def _entrada(self, palavra: str) -> Optional[EntradaDoIndice]:
        if self._hash is not None:
            return self._hash.get(palavra)
        return self._palavras.consulta_chave(palavra, se_ausente="none")

    def adiciona(self, palavra: str, linha: int, posicao: int) -> None:
        p = normaliza(palavra)
        entrada = self._entrada(p)
        if entrada is None:
            entrada = EntradaDoIndice(p)
            self._palavras.insere_no_fim(entrada)
            if self._hash is not None:
                self._hash[p] = entrada
        entrada.ocorrencias.insere_no_fim(Ocorrencia(linha, posicao))

    def indexa_texto(self, texto: str) -> None:
        for num, linha in enumerate(texto.splitlines(), start=1):
            for pos, m in enumerate(_PALAVRA.finditer(linha), start=1):
                self.adiciona(m.group(), num, pos)

    def indexa_arquivo(self, caminho: str, encoding: str = "utf-8") -> None:
        """Indexa um .txt linha a linha (sem carregar o arquivo inteiro)."""
        with open(caminho, encoding=encoding) as f:
            for num, linha in enumerate(f, start=1):
                for pos, m in enumerate(_PALAVRA.finditer(linha), start=1):
                    self.adiciona(m.group(), num, pos)

    def ocorrencias(self, palavra: str) -> List[Ocorrencia]:
        """Onde a palavra aparece? Lista vazia se não aparece."""
        entrada = self._entrada(normaliza(palavra))
        return [] if entrada is None else list(entrada.ocorrencias)

    def palavras(self) -> List[str]:
        return [e.palavra for e in self._palavras]

    def total_ocorrencias(self) -> int:
        return sum(len(e.ocorrencias) for e in self._palavras)

    def ordena_alfabeticamente(self) -> None:
        """Ordena a lista de palavras (bolha, O(V²): use só em vocabulários pequenos)."""
        self._palavras.ordena()

    def __str__(self) -> str:
        return "\n".join(repr(e) for e in self._palavras)
