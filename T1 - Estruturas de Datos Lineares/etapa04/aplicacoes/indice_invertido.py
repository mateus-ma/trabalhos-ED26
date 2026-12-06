import re
from dataclasses import dataclass
from estruturas.lista_simples import ListaSimples

@dataclass
class Palavra:
    texto: str
    ocorrencias: ListaSimples

class IndiceInvertido:
    def __init__(self, texto):
        self.palavras = ListaSimples(chave=lambda p: p.texto)
        for linha, conteudo in enumerate(texto.splitlines(), 1):
            for posicao, palavra in enumerate(re.findall(r'[^\W_]+', conteudo.casefold()), 1):
                try:
                    entrada = self.palavras.buscar(palavra)
                except KeyError:
                    entrada = Palavra(palavra, ListaSimples())
                    self.palavras.inserir_fim(entrada)
                entrada.ocorrencias.inserir_fim((linha, posicao))

    def consultar(self, palavra):
        return self.palavras.buscar(palavra.casefold()).ocorrencias
