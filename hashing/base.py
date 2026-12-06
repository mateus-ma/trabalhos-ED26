"""Classe abstrata ``TabelaHash``: API comum, estatísticas e política de rehash.

Cada subclasse define apenas o *armazenamento* e o *tratamento de colisões*
(endereçamento aberto, encadeamento exterior, encadeamento interior, baldes).
A base cuida do resto: conversão de chaves, política para chave repetida,
estatísticas de custo e o rehash automático.

**Duplicata = colisão com chave igual.** Toda rotina de tratamento de colisão
percorre as posições candidatas comparando chaves; ao encontrar uma chave
igual à que está sendo inserida ela chama ``_trata_igual``, que aplica
``se_existir`` (``"erro"``, ``"substitui"`` ou ``"ignora"``) e avisa
``ao_duplicar``. É essa alteração da resolução de colisões que transforma a
tabela num deduplicador (``aplicacoes/deduplicacao.py``).

**Quando atualizar a função hash.** O custo de uma operação é medido em
*sondagens* (posições ou nós examinados). Com uma boa função ele fica
constante; com muitas colisões cresce até O(n), como numa lista encadeada.
A ``PoliticaRehash`` usa essa medida: se o fator de carga passa do limite,
a tabela cresce; se a carga está baixa e mesmo assim a média móvel das
sondagens passa de ``custo_max``, o problema é a função, e a tabela troca
de função (``FuncaoHash.renovada()``) e redistribui as chaves.
"""
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Iterator, List, Optional, Tuple

from .chaves import chave_para_inteiro
from .excecoes import ChaveDuplicadaError, ChaveNaoEncontradaError, TabelaCheiaError
from .funcoes import Divisao, FuncaoHash, proximo_primo

_FALTA = object()
SE_EXISTIR = ("erro", "substitui", "ignora")

# resultados internos de _insere
NOVO, SUBSTITUIDO, IGNORADO, CHEIA = "novo", "substituido", "ignorado", "cheia"


class _Removido:
    """Marca de posição removida (lápide) no endereçamento aberto e no interior."""
    __slots__ = ()

    def __repr__(self) -> str:
        return "REMOVIDO"


REMOVIDO = _Removido()


class Entrada:
    """Item armazenado na tabela: a chave original, o dado e o inteiro da chave."""
    __slots__ = ("chave", "dado", "k")

    def __init__(self, chave: Any, dado: Any, k: int) -> None:
        self.chave, self.dado, self.k = chave, dado, k

    def __repr__(self) -> str:
        return f"Entrada({self.chave!r}, {self.dado!r})"


@dataclass
class Estatisticas:
    """Contadores acumulados desde a criação (ou desde ``zera()``)."""
    insercoes: int = 0            # chaves novas inseridas
    colisoes: int = 0             # inserções cuja posição de origem já tinha outra chave
    duplicatas: int = 0           # inserções de chave já existente (colisão com chave igual)
    sondagens_insercao: int = 0   # posições/nós examinados nas inserções
    buscas: int = 0
    sondagens_busca: int = 0
    remocoes: int = 0
    redimensionamentos: int = 0
    trocas_de_funcao: int = 0

    def zera(self) -> None:
        for nome in self.__dataclass_fields__:
            setattr(self, nome, 0)

    @property
    def media_sondagens_insercao(self) -> float:
        total = self.insercoes + self.duplicatas
        return self.sondagens_insercao / total if total else 0.0

    @property
    def media_sondagens_busca(self) -> float:
        return self.sondagens_busca / self.buscas if self.buscas else 0.0


@dataclass
class PoliticaRehash:
    """Quando redimensionar a tabela e quando trocar a função de hash.

    * ``carga_max``: fator de carga máximo; acima dele a tabela cresce
      (``crescimento`` × m, arredondado para primo). ``None`` = padrão da classe.
    * ``custo_max``: média máxima de sondagens por inserção, medida nas últimas
      ``janela`` inserções. Se for ultrapassada com a carga abaixo do limite,
      a função é trocada por ``funcao.renovada()``. ``None`` desliga a troca.
    """
    carga_max: Optional[float] = None
    custo_max: Optional[float] = None
    janela: int = 64
    crescimento: int = 2

    def __post_init__(self) -> None:
        if self.carga_max is not None and self.carga_max <= 0:
            raise ValueError("carga_max deve ser positiva")
        if self.custo_max is not None and self.custo_max < 1:
            raise ValueError("custo_max deve ser ≥ 1 (toda operação examina ao menos uma posição)")
        if self.janela < 1 or self.crescimento < 2:
            raise ValueError("janela ≥ 1 e crescimento ≥ 2")


@dataclass
class Evento:
    """Registro de um rehash (para o relatório e os experimentos)."""
    tipo: str                 # "redimensionamento" ou "troca de funcao"
    n: int
    m_antes: int
    m_depois: int
    funcao_antes: str
    funcao_depois: str
    custo_medio: float        # média de sondagens na janela que disparou o evento
    extras: Dict[str, Any] = field(default_factory=dict)


class TabelaHash(ABC):
    """Tabela hash abstrata.

    ``capacidade`` é arredondada para o primo seguinte. ``funcao`` é qualquer
    ``FuncaoHash`` (padrão: divisão). Com ``redimensiona=False`` a tabela
    nunca cresce nem troca de função (útil para medir uma função isolada).
    """
    carga_max_padrao = 0.75
    nome_metodo = "abstrato"

    def __init__(self, capacidade: int = 11, funcao: Optional[FuncaoHash] = None,
                 politica: Optional[PoliticaRehash] = None, redimensiona: bool = True) -> None:
        if capacidade < 1:
            raise ValueError("capacidade deve ser positiva")
        self.funcao: FuncaoHash = funcao if funcao is not None else Divisao()
        self.politica = politica if politica is not None else PoliticaRehash()
        self.redimensiona = redimensiona
        self.stats = Estatisticas()
        self.eventos: List[Evento] = []
        self.ao_duplicar: Optional[Callable[[Entrada, Any, Any], None]] = None
        self._janela: deque = deque(maxlen=self.politica.janela)
        self._n = 0
        self._m = proximo_primo(capacidade)
        self._cria_armazenamento(self._m)

    # ------------------------------------------------------------------ abstratos
    @abstractmethod
    def _cria_armazenamento(self, m: int) -> None:
        """Cria a estrutura linear indexada (``list``) para ``m`` posições de endereço."""

    @abstractmethod
    def _insere(self, chave: Any, k: int, dado: Any, se_existir: str) -> Tuple[str, int, bool]:
        """Insere ou trata a chave igual. Devolve (resultado, sondagens, colidiu)."""

    @abstractmethod
    def _busca(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        """Entrada da chave (ou None) e número de sondagens."""

    @abstractmethod
    def _remove(self, chave: Any, k: int) -> Tuple[Optional[Entrada], int]:
        """Retira a entrada da chave (ou devolve None) e o número de sondagens."""

    @abstractmethod
    def _entradas(self) -> Iterator[Entrada]:
        """Todas as entradas armazenadas (ordem do armazenamento)."""

    # ------------------------------------------------------------------ tamanho
    @property
    def m(self) -> int:
        """Número de endereços que a função de hash pode produzir."""
        return self._m

    @property
    def capacidade_total(self) -> int:
        """Quantos itens cabem na estrutura (m, m + porão, m × balde...)."""
        return self._m

    @property
    def fator_carga(self) -> float:
        return self._n / self.capacidade_total

    @property
    def carga_max(self) -> float:
        return self.politica.carga_max if self.politica.carga_max is not None else self.carga_max_padrao

    def _ocupacao(self) -> int:
        """Posições ocupadas para fins de redimensionamento (inclui lápides onde houver)."""
        return self._n

    def __len__(self) -> int:
        return self._n

    # ------------------------------------------------------------------ API pública
    def insere(self, chave: Any, dado: Any = None, se_existir: str = "erro") -> bool:
        """Insere (chave, dado). Devolve True se a chave era nova.

        Se a chave já existe (colisão com chave igual): ``"erro"`` lança
        ChaveDuplicadaError, ``"substitui"`` troca o dado, ``"ignora"`` mantém
        o primeiro. Nos dois últimos casos devolve False.
        """
        if se_existir not in SE_EXISTIR:
            raise ValueError(f"se_existir deve ser um de {SE_EXISTIR}")
        k = chave_para_inteiro(chave)
        while True:
            resultado, sondagens, colidiu = self._insere(chave, k, dado, se_existir)
            if resultado != CHEIA:
                break
            if not self.redimensiona:
                raise TabelaCheiaError(f"sem posição livre para {chave!r} (m={self._m})")
            self._rehash(self._novo_tamanho(), self.funcao, "redimensionamento",
                         {"motivo": "sem posição livre na sequência de sondagem"})
        self.stats.sondagens_insercao += sondagens
        if resultado == NOVO:
            self._n += 1
            self.stats.insercoes += 1
            self.stats.colisoes += colidiu
            self._depois_de_inserir(sondagens)
            return True
        return False

    def busca(self, chave: Any, padrao: Any = _FALTA) -> Any:
        """Dado associado à chave; sem a chave, ``padrao`` ou ChaveNaoEncontradaError."""
        entrada, sondagens = self._busca(chave, chave_para_inteiro(chave))
        self.stats.buscas += 1
        self.stats.sondagens_busca += sondagens
        if entrada is None:
            if padrao is _FALTA:
                raise ChaveNaoEncontradaError(chave)
            return padrao
        return entrada.dado

    def remove(self, chave: Any, padrao: Any = _FALTA) -> Any:
        """Retira a chave e devolve o dado; sem a chave, ``padrao`` ou ChaveNaoEncontradaError."""
        entrada, _ = self._remove(chave, chave_para_inteiro(chave))
        if entrada is None:
            if padrao is _FALTA:
                raise ChaveNaoEncontradaError(chave)
            return padrao
        self._n -= 1
        self.stats.remocoes += 1
        self._depois_de_remover()
        return entrada.dado

    def __contains__(self, chave: Any) -> bool:
        return self._busca(chave, chave_para_inteiro(chave))[0] is not None

    def __getitem__(self, chave: Any) -> Any:
        return self.busca(chave)

    def __setitem__(self, chave: Any, dado: Any) -> None:
        self.insere(chave, dado, se_existir="substitui")

    def __delitem__(self, chave: Any) -> None:
        self.remove(chave)

    def __iter__(self) -> Iterator[Any]:
        return (e.chave for e in self._entradas())

    def itens(self) -> Iterator[Tuple[Any, Any]]:
        return ((e.chave, e.dado) for e in self._entradas())

    def limpa(self) -> None:
        self._n = 0
        self._janela.clear()
        self._cria_armazenamento(self._m)

    def __repr__(self) -> str:
        return (f"{type(self).__name__}(n={self._n}, m={self._m}, carga={self.fator_carga:.2f}, "
                f"funcao={self.funcao!r})")

    # ------------------------------------------------------------------ medidas
    def sondagens_de(self, chave: Any) -> int:
        """Sondagens de uma busca pela chave (sem alterar as estatísticas)."""
        return self._busca(chave, chave_para_inteiro(chave))[1]

    def custo_medio_busca(self) -> float:
        """Média de sondagens de uma busca bem-sucedida, sobre todas as chaves guardadas."""
        entradas = list(self._entradas())
        if not entradas:
            return 0.0
        return sum(self._busca(e.chave, e.k)[1] for e in entradas) / len(entradas)

    def maior_custo_busca(self) -> int:
        return max((self._busca(e.chave, e.k)[1] for e in self._entradas()), default=0)

    # ------------------------------------------------------------------ chave igual
    def _trata_igual(self, entrada: Entrada, chave: Any, dado: Any, se_existir: str) -> str:
        """Colisão com chave igual (duplicata): aplica a política e avisa ``ao_duplicar``.

        A duplicata é contada aqui, onde é detectada, inclusive quando a
        política é ``"erro"`` (a tentativa rejeitada também é uma duplicata).
        """
        self.stats.duplicatas += 1
        if se_existir == "erro":
            raise ChaveDuplicadaError(chave)
        if self.ao_duplicar is not None:
            self.ao_duplicar(entrada, chave, dado)
        if se_existir == "substitui":
            entrada.dado = dado
            return SUBSTITUIDO
        return IGNORADO

    # ------------------------------------------------------------------ rehash
    def _novo_tamanho(self) -> int:
        return proximo_primo(self.politica.crescimento * self._m + 1)

    def _depois_de_inserir(self, sondagens: int) -> None:
        self._janela.append(sondagens)
        if not self.redimensiona:
            return
        if self._ocupacao() / self.capacidade_total > self.carga_max:
            self._rehash(self._novo_tamanho(), self.funcao, "redimensionamento",
                         {"motivo": "fator de carga acima do limite"})
            return
        custo_max = self.politica.custo_max
        if (custo_max is not None and len(self._janela) == self._janela.maxlen
                and sum(self._janela) / len(self._janela) > custo_max):
            self._rehash(self._m, self.funcao.renovada(), "troca de funcao",
                         {"motivo": "colisões demais com carga baixa"})

    def _depois_de_remover(self) -> None:
        """Gancho para subclasses com lápides (limpeza periódica)."""

    def _rehash(self, m: int, funcao: FuncaoHash, tipo: str, extras: Optional[dict] = None) -> None:
        """Reconstrói a tabela com ``m`` endereços e ``funcao``, reinserindo tudo."""
        custo = sum(self._janela) / len(self._janela) if self._janela else 0.0
        evento = Evento(tipo, self._n, self._m, m, repr(self.funcao), repr(funcao), custo, extras or {})
        antigas = list(self._entradas())
        self.funcao = funcao
        self._m = m
        while True:
            self._cria_armazenamento(m)
            if all(self._insere(e.chave, e.k, e.dado, "erro")[0] == NOVO for e in antigas):
                break
            # sequência de sondagem sem posição livre (só na quadrática): cresce mais
            m = proximo_primo(self.politica.crescimento * m + 1)
            self._m = evento.m_depois = m
        self._janela.clear()
        self.eventos.append(evento)
        if tipo == "troca de funcao":
            self.stats.trocas_de_funcao += 1
        else:
            self.stats.redimensionamentos += 1
