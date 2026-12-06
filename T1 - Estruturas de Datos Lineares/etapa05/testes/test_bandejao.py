from datetime import datetime, timedelta
import pytest
from estruturas.queue import Queue
from estruturas.deque import Deque
from aplicacoes.fila_bandejao import Bandejao

def test_fifo():
    q=Queue(); q.enfileirar(1); q.enfileirar(2)
    assert q.frente()==1 and q.desenfileirar()==1 and q.desenfileirar()==2
    with pytest.raises(IndexError): q.desenfileirar()

def test_deque():
    d=Deque(); d.adicionar_inicio(1); d.adicionar_fim(2); d.adicionar_inicio(0)
    assert d.retirar_fim()==2 and d.retirar_inicio()==0 and d.retirar_inicio()==1

@pytest.fixture
def fila():
    b=Bandejao(3,lambda:datetime(2026,12,6,12))
    for n in ['Ana','Bia','Caio']: b.entrar(n)
    return b

def minutos(b): return [x['Minutos restantes'] for x in b.estimativas()]

def test_previsao(fila):
    assert minutos(fila)==[3,6,9]
    assert fila.previsao_entrada().minute==12

def test_cancelamento(fila):
    fila.cancelar(2); assert minutos(fila)==[3,6]

def test_atraso(fila):
    fila.entregar(fila.primeiro+timedelta(minutes=2)); assert minutos(fila)==[8,11]

def test_adiantamento(fila):
    fila.entregar(fila.primeiro-timedelta(minutes=2)); assert minutos(fila)==[4,7]

def test_ausencia(fila):
    fila.ausencia(); assert minutos(fila)==[3,6]

def test_contagem(fila):
    assert fila.estimativas(fila.relogio()+timedelta(minutes=1))[0]['Minutos restantes']==2

def test_validacao():
    with pytest.raises(ValueError): Bandejao(0)
    with pytest.raises(ValueError): Bandejao().entrar(' ')
