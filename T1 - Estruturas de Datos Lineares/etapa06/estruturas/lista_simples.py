from .estrutura_linear import EstruturaLinear, T
from .no import NoSimples

class ListaSimples(EstruturaLinear[T]):
    def __init__(self, dados=(), capacidade=None, chave=None):
        super().__init__(capacidade, chave)
        self._inicio = self._fim = None
        self.carregar(dados)

    def _no(self, i):
        self._validar_indice(i)
        if i == len(self)-1:
            return self._fim
        atual = self._inicio
        for _ in range(i):
            atual = atual.proximo
        return atual

    def __iter__(self):
        atual = self._inicio
        while atual is not None:
            yield atual.dado
            atual = atual.proximo

    def inserir(self, i, dado):
        self._validar_indice(i, True)
        self._validar_capacidade()
        novo = NoSimples(dado)
        if i == 0:
            novo.proximo = self._inicio
            self._inicio = novo
        else:
            anterior = self._no(i-1)
            novo.proximo = anterior.proximo
            anterior.proximo = novo
        if i == len(self):
            self._fim = novo
        self._tamanho += 1
        self._invalidar_busca()

    def remover(self, i):
        self._validar_indice(i)
        if i == 0:
            removido = self._inicio
            self._inicio = removido.proximo
            if len(self) == 1:
                self._fim = None
        else:
            anterior = self._no(i-1)
            removido = anterior.proximo
            anterior.proximo = removido.proximo
            if removido is self._fim:
                self._fim = anterior
        self._tamanho -= 1
        self._invalidar_busca()
        return removido.dado

    def consultar(self, i):
        return self._no(i).dado

    def atualizar(self, i, dado):
        self._no(i).dado = dado
        self._invalidar_busca()

    def inserir_lista(self, i, outra):
        # Transfere a cadeia inteira, sem compartilhar nós entre listas.
        self._validar_indice(i, True)
        if outra is self or type(outra) is not type(self):
            raise ValueError('Lista de origem incompatível')
        if self._capacidade is not None and len(self)+len(outra)>self._capacidade:
            raise OverflowError('Capacidade insuficiente')
        if not len(outra):
            return
        if i == 0:
            outra._fim.proximo = self._inicio
            self._inicio = outra._inicio
        else:
            anterior = self._no(i-1)
            outra._fim.proximo = anterior.proximo
            anterior.proximo = outra._inicio
        if i == len(self):
            self._fim = outra._fim
        self._tamanho += len(outra)
        outra._inicio = outra._fim = None
        outra._tamanho = 0
        self._invalidar_busca()
        outra._invalidar_busca()

    def concatenar(self, outra):
        self.inserir_lista(len(self), outra)

    def separar(self, i):
        # Retorna o sufixo a partir de i; mantém o prefixo na origem.
        self._validar_indice(i, True)
        nova = ListaSimples(chave=self._chave)
        if i == len(self):
            return nova
        nova._inicio = self._no(i)
        nova._fim = self._fim
        nova._tamanho = len(self)-i
        if i == 0:
            self._inicio = self._fim = None
        else:
            self._fim = self._no(i-1)
            self._fim.proximo = None
        self._tamanho = i
        self._invalidar_busca()
        return nova

    def separar_chave(self, chave):
        return self.separar(self._indice_chave(chave))

    def _swap_nos(self, a, b):
        a.dado, b.dado = b.dado, a.dado
        self._invalidar_busca()

    def swap(self, i):
        self._validar_indice(i+1)
        a = self._no(i)
        self._swap_nos(a, a.proximo)

    def ordenar(self):
        # Percorre referências diretamente: O(n²), sem buscas por índice.
        for limite in range(len(self)-1, 0, -1):
            atual = self._inicio
            trocou = False
            for _ in range(limite):
                seguinte = atual.proximo
                if self._chave(atual.dado) > self._chave(seguinte.dado):
                    self._swap_nos(atual, seguinte)
                    trocou = True
                atual = seguinte
            if not trocou:
                break
