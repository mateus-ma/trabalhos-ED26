from datetime import datetime, timedelta
from dataclasses import dataclass
from math import isfinite
from estruturas.queue import Queue

@dataclass(frozen=True)
class Pedido:
    senha: int
    nome: str

class Bandejao:
    """Agenda FIFO com relógio injetável para testes e simulação."""
    def __init__(self, media=3, relogio=datetime.now):
        if not isfinite(media) or media <= 0:
            raise ValueError('Tempo médio deve ser positivo')
        self.media = media
        self.relogio = relogio
        self.fila = Queue(chave=lambda p: p.senha)
        self.proxima_senha = 1
        self.primeiro = None

    def _intervalo(self):
        return timedelta(minutes=self.media)

    def previsao_entrada(self, agora=None):
        agora = agora or self.relogio()
        if not self.fila:
            return agora + self._intervalo()
        return max(agora, self.primeiro) + len(self.fila)*self._intervalo()

    def entrar(self, nome):
        if not nome.strip():
            raise ValueError('Informe um nome')
        if not self.fila:
            self.primeiro = self.previsao_entrada()
        p = Pedido(self.proxima_senha, nome.strip())
        self.fila.enfileirar(p)
        self.proxima_senha += 1
        return p

    def cancelar(self, senha):
        p = self.fila.remover_chave(senha)
        if not self.fila:
            self.primeiro = None
        return p

    def entregar(self, horario=None):
        horario = horario or self.relogio()
        p = self.fila.desenfileirar()
        self.primeiro = horario + self._intervalo() if self.fila else None
        return p

    def ausencia(self):
        # O próximo assume o horário do pedido ausente.
        p = self.fila.desenfileirar()
        if not self.fila:
            self.primeiro = None
        return p

    def estimativas(self, agora=None):
        agora = agora or self.relogio()
        if not self.fila:
            return []
        base = max(agora, self.primeiro)
        resultado = []
        for i,p in enumerate(self.fila):
            horario = base + i*self._intervalo()
            resultado.append({'Senha':p.senha,'Nome':p.nome,'Posição':i+1,
                              'Minutos restantes':round((horario-agora).total_seconds()/60,2),
                              'Hora atual':agora.strftime('%H:%M:%S'),
                              'Retirada':horario.strftime('%H:%M:%S')})
        return resultado
