"""Cópia FIEL do código-base do professor (ListaEncadeadaSimples_01.ipynb).

Só serve de objeto de estudo: os testes em ``tests/test_codigo_base_professor.py``
demonstram, com execução real, os defeitos desse código-base que a nova
hierarquia corrige. Não use em outras partes do projeto.
"""


class Pessoa(object):
  def __init__(self, chave, nome, idade) -> None:
    self.chave = chave
    self.nome = nome
    self.idade = idade
  def __str__(self) -> str:
    return f"{{CPF={self.chave}, Nome={self.nome}, Idade={self.idade}}}"


class NoDaLista:
  def __init__(self, dado) -> None:
    self.dado = dado
    self.prox = None


class ListaEncadeadaSimples:
  def __init__(self) -> None:
    self.inicio = None
    self.fim = None

  def insereNoInicio(self, dado) -> None:
    novoNo = NoDaLista(dado)
    if self.inicio == None:
      self.inicio = novoNo
      self.fim = novoNo
    else:
      novoNo.prox = self.inicio
      self.inicio = novoNo

  def insereNoFim(self, dado) -> None:
    novoNo = NoDaLista(dado)
    if self.inicio == None:
      self.inicio = novoNo
      self.fim = novoNo
    else:
      self.fim.prox = novoNo
      self.fim = novoNo

  def insereNaPosicao(self, dado, posicao) -> None:
    """ implementar a inserção em uma dada posição da lista """
    novoNo = NoDaLista(dado)
    if posicao == 1:
      self.insereNoInicio(dado)
    else:
      aux = self.inicio
      while aux:
        posicao = posicao - 1
        if posicao == 1:
          novoNo.prox = aux.prox
          aux.prox = novoNo
          break
        aux = aux.prox

  def deletaDoInicio(self) -> object:
    dado = self.inicio.dado
    self.inicio = self.inicio.prox # isso retira da lista o no mas não o apaga
    #del ?? como resolve a exclusão da memoria do No da lista que foi deletado//
    return dado

  def consulta(self, chaveDeBusca) -> object:
    """ implementar a consulta do dado no inicio da lista """
    aux = self.inicio
    while aux != None:
      if aux.dado.chave == chaveDeBusca:
        return aux.dado
      aux = aux.prox
    return None

  def percorre(self) -> list:
    """(adaptado: devolve lista em vez de imprimir, para ser testável)"""
    saida, aux = [], self.inicio
    while aux != None:
      saida.append(aux.dado)
      aux = aux.prox
    return saida
