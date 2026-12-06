from .lista_dupla import ListaDupla

class Queue(ListaDupla):
    """Fila FIFO: interface de atendimento sobre a lista dupla herdada."""
    def enfileirar(self, dado):
        self.inserir_fim(dado)

    def desenfileirar(self):
        return self.remover_inicio()

    def frente(self):
        return self.consultar_inicio()
