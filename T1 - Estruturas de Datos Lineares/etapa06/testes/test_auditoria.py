import pytest
from estruturas.lista_simples import ListaSimples
from estruturas.lista_dupla import ListaDupla
from estruturas.queue import Queue
from estruturas.deque import Deque
from aplicacoes.editor_geometrico import Figura
from datetime import datetime,timedelta
from aplicacoes.fila_bandejao import Bandejao

@pytest.mark.parametrize('cls',[ListaSimples,ListaDupla,Queue,Deque])
def test_indice_fracionario(cls):
    l=cls([1,2,3])
    with pytest.raises(TypeError): l.inserir(0.5,4)
    assert list(l)==[1,2,3]

def test_extremo_duplo_sem_percurso():
    l=ListaDupla([1,2]); l._no=lambda i: pytest.fail('percurso desnecessario')
    l.inserir_inicio(0); l.inserir_fim(3)
    assert list(l)==[0,1,2,3]

def test_edicao_nao_remove_vertice():
    f=Figura('a',[(0,0),(2,0),(2,2),(0,2)])
    with pytest.raises(ValueError): f.editar(3,(0,0))
    assert len(f.vertices)==4

def test_editar_subsequencia():
    f=Figura('a',[(0,0),(2,0),(2,2),(0,2)])
    f.editar_intervalo(1,[(3,0),(3,2)])
    assert list(f.vertices)==[(0,0),(3,0),(3,2),(0,2)]

def test_entrega_real_nao_simulada():
    agora=datetime(2026,12,6,12)
    b=Bandejao(3,lambda:agora)
    b.entrar('a'); b.entrar('b'); agora+=timedelta(minutes=5)
    b.entregar(); assert b.primeiro==agora+timedelta(minutes=3)

def test_capacidade_fracionaria():
    with pytest.raises(TypeError): ListaSimples(capacidade=1.5)
