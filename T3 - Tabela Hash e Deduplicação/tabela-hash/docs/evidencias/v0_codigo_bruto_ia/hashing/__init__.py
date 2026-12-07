"""Tabela hash com funções de dispersão e métodos de colisão intercambiáveis."""
from .base import Entrada, Estatisticas, Evento, PoliticaRehash, TabelaHash
from .baldes import TabelaBaldes
from .chaves import chave_para_inteiro
from .encadeamento import TabelaEncadeamentoExterior, TabelaEncadeamentoInterior
from .enderecamento_aberto import SONDAGENS, TabelaEnderecamentoAberto
from .excecoes import ChaveDuplicadaError, ChaveNaoEncontradaError, TabelaCheiaError
from .funcoes import (FUNCOES, Divisao, Dobra, Extracao, FuncaoHash, MeioQuadrado, Multiplicacao,
                      Raiz, Universal, por_nome, proximo_primo)

# Métodos de tratamento de colisão disponíveis, por nome (usado nos experimentos e testes).
METODOS = {
    "linear": lambda **kw: TabelaEnderecamentoAberto(sondagem="linear", **kw),
    "quadratica": lambda **kw: TabelaEnderecamentoAberto(sondagem="quadratica", **kw),
    "duplo": lambda **kw: TabelaEnderecamentoAberto(sondagem="duplo", **kw),
    "exterior": lambda **kw: TabelaEncadeamentoExterior(**kw),
    "interior": lambda **kw: TabelaEncadeamentoInterior(**kw),
    "baldes": lambda **kw: TabelaBaldes(**kw),
}


def cria_tabela(metodo: str, **parametros) -> TabelaHash:
    """Cria uma tabela pelo nome do método de colisão (``linear``, ``exterior``, ``baldes``...)."""
    try:
        return METODOS[metodo](**parametros)
    except KeyError:
        raise ValueError(f"método desconhecido: {metodo!r}; opções: {sorted(METODOS)}") from None


__all__ = [
    "TabelaHash", "Entrada", "Estatisticas", "Evento", "PoliticaRehash",
    "TabelaEnderecamentoAberto", "TabelaEncadeamentoExterior", "TabelaEncadeamentoInterior",
    "TabelaBaldes", "SONDAGENS", "METODOS", "cria_tabela",
    "FuncaoHash", "Divisao", "Multiplicacao", "Dobra", "MeioQuadrado", "Extracao", "Raiz",
    "Universal", "FUNCOES", "por_nome", "proximo_primo", "chave_para_inteiro",
    "ChaveNaoEncontradaError", "ChaveDuplicadaError", "TabelaCheiaError",
]
