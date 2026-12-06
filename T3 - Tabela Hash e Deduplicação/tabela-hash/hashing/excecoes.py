"""Exceções de domínio da tabela hash."""


class ChaveNaoEncontradaError(KeyError):
    """A chave procurada não está na tabela (também é um KeyError)."""


class ChaveDuplicadaError(KeyError):
    """Inserção de uma chave que já está na tabela, com ``se_existir="erro"``."""


class TabelaCheiaError(RuntimeError):
    """Não há posição livre e o redimensionamento automático está desligado."""
