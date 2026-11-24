"""Problema da fila do bandejão.

Modelo de tempo
---------------
O prato da frente fica pronto em ``_pronto``; o da posição ``p`` (0 = frente)
fica pronto em ``max(_pronto, agora) + p * tempo_medio``. Quando a fila está
vazia, quem entrar recebe o prato em ``agora + tempo_medio``.

Todas as operações recebem ``agora`` (``datetime``) explicitamente, o que torna
a simulação determinística e testável; sem argumento usam ``datetime.now()``.
Os métodos que alteram a fila devolvem a lista de :class:`Atualizacao` dos
usuários cuja previsão mudou **em relação à última previsão informada a eles**
(o que o APP deveria notificar).
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

from estruturas import ChaveNaoEncontradaError, EstruturaVaziaError, Fila


@dataclass
class Pedido:
    usuario: str
    nome: str = ""
    hora_prevista: Optional[datetime] = None     # última previsão INFORMADA ao usuário

    @property
    def chave(self) -> str:
        return self.usuario


@dataclass(frozen=True)
class Contador:
    """Contador regressivo mostrado no APP."""
    usuario: Optional[str]
    posicao: int                 # 0 = frente da fila
    minutos_restantes: float
    hora_atual: datetime
    hora_retirada: datetime


@dataclass(frozen=True)
class Atualizacao:
    usuario: str
    antiga: datetime
    nova: datetime

    @property
    def delta_minutos(self) -> float:
        return (self.nova - self.antiga).total_seconds() / 60


class Bandejao:
    def __init__(self, tempo_medio: timedelta = timedelta(minutes=2), *,
                 tolerancia: timedelta = timedelta(minutes=2),
                 alfa: float = 0.5, capacidade: Optional[int] = None) -> None:
        if not 0 < alfa <= 1:
            raise ValueError("alfa deve estar em (0, 1]")
        self.fila = Fila(capacidade=capacidade)
        self.tempo_medio = tempo_medio
        self.tolerancia = tolerancia
        self.alfa = alfa
        self._pronto: Optional[datetime] = None
        self._inicio_atend: Optional[datetime] = None

    # -- previsões -------------------------------------------------------------
    @staticmethod
    def _agora(agora: Optional[datetime]) -> datetime:
        return agora or datetime.now()

    def _hora_da_posicao(self, p: int, agora: datetime) -> datetime:
        if self.fila.esta_vazia():
            return agora + self.tempo_medio
        return max(self._pronto, agora) + p * self.tempo_medio

    def _previsoes(self, agora: datetime) -> Dict[str, datetime]:
        return {ped.usuario: self._hora_da_posicao(i, agora)
                for i, ped in enumerate(self.fila)}

    def _diferencas(self, agora: datetime) -> List[Atualizacao]:
        """Compara a previsão atual com a última informada a cada usuário,
        devolve o que mudou e registra a nova previsão como informada."""
        depois = self._previsoes(agora)
        mudancas = []
        for ped in self.fila:
            nova = depois[ped.usuario]
            if ped.hora_prevista != nova:
                mudancas.append(Atualizacao(ped.usuario, ped.hora_prevista, nova))
                ped.hora_prevista = nova
        return mudancas

    def previsao_para_novo_usuario(self, agora: Optional[datetime] = None) -> Contador:
        """Tempo de espera que um usuário teria se entrasse agora na fila."""
        agora = self._agora(agora)
        pos = len(self.fila)
        hora = self._hora_da_posicao(pos, agora)
        return Contador(None, pos, (hora - agora).total_seconds() / 60, agora, hora)

    def contador(self, usuario: str, agora: Optional[datetime] = None) -> Contador:
        agora = self._agora(agora)
        pos = self.fila.indice_da_chave(usuario)
        if pos is None:
            raise ChaveNaoEncontradaError(f"usuário {usuario!r} não está na fila")
        hora = self._hora_da_posicao(pos, agora)
        minutos = max(0.0, (hora - agora).total_seconds() / 60)
        return Contador(usuario, pos, minutos, agora, hora)

    # -- eventos --------------------------------------------------------------
    def entra(self, usuario: str, agora: Optional[datetime] = None, nome: str = "") -> Contador:
        agora = self._agora(agora)
        if usuario in self.fila:
            raise ValueError(f"usuário {usuario!r} já está na fila")
        if self.fila.esta_vazia():
            self._pronto = agora + self.tempo_medio
            self._inicio_atend = agora
        pedido = Pedido(usuario, nome)
        self.fila.enfileira(pedido)
        pedido.hora_prevista = self._hora_da_posicao(len(self.fila) - 1, agora)
        return self.contador(usuario, agora)

    def desiste(self, usuario: str, agora: Optional[datetime] = None) -> List[Atualizacao]:
        """Retira o usuário da fila; os que estavam depois dele são atualizados."""
        agora = self._agora(agora)
        pos = self.fila.indice_da_chave(usuario)
        if pos is None:
            raise ChaveNaoEncontradaError(f"usuário {usuario!r} não está na fila")
        self.fila.remove_na_posicao(pos)
        if pos == 0:
            self._proximo_assume(max(self._pronto, agora))   # prato em preparo é reaproveitado
        return self._diferencas(agora)

    def nao_compareceu(self, agora: Optional[datetime] = None) -> Tuple[Pedido, List[Atualizacao]]:
        """O prato da frente está pronto e o dono não apareceu: o próximo assume
        o lugar (e o prato) agora; os demais adiantam."""
        agora = self._agora(agora)
        if self.fila.esta_vazia():
            raise EstruturaVaziaError("fila vazia")
        if agora < self._pronto:
            raise ValueError("o prato da frente ainda não ficou pronto")
        ausente = self.fila.desenfileira()
        self._proximo_assume(agora)
        return ausente, self._diferencas(agora)

    def entrega(self, agora: Optional[datetime] = None) -> Tuple[Pedido, List[Atualizacao]]:
        """O prato da frente foi entregue em ``agora`` (real).

        Se o desvio em relação à previsão excede ``tolerancia`` (atraso ou
        adiantamento), o tempo médio é recalibrado por média móvel exponencial
        com o tempo de atendimento observado. O próximo prato começa a contar
        a partir de ``agora``, de modo que o desvio se propaga aos demais.
        """
        agora = self._agora(agora)
        if self.fila.esta_vazia():
            raise EstruturaVaziaError("fila vazia")
        if abs(agora - self._pronto) > self.tolerancia:
            observado = max(agora - self._inicio_atend, timedelta(seconds=1))
            self.tempo_medio = (1 - self.alfa) * self.tempo_medio + self.alfa * observado
        entregue = self.fila.desenfileira()
        if not self.fila.esta_vazia():
            self._inicio_atend = agora
            self._pronto = agora + self.tempo_medio
        return entregue, self._diferencas(agora)

    def _proximo_assume(self, pronto: datetime) -> None:
        if self.fila.esta_vazia():
            self._pronto = self._inicio_atend = None
        else:
            self._pronto = pronto
            self._inicio_atend = pronto - self.tempo_medio

    def situacao(self, agora: Optional[datetime] = None) -> List[Contador]:
        agora = self._agora(agora)
        return [self.contador(p.usuario, agora) for p in self.fila]
