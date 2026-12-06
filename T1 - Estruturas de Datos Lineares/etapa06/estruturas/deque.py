from .queue import Queue

class Deque(Queue):
    """Fila de duas extremidades."""
    def adicionar_inicio(self, dado):
        self.inserir_inicio(dado)

    def adicionar_fim(self, dado):
        self.inserir_fim(dado)

    def retirar_inicio(self):
        return self.remover_inicio()

    def retirar_fim(self):
        return self.remover_fim()
