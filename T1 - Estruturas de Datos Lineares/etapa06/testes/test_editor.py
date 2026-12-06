import pytest
from estruturas.lista_dupla import ListaDupla
from aplicacoes.editor_geometrico import Figura, ler_figuras

@pytest.mark.parametrize('circular',[True,False])
def test_dupla(circular):
    l=ListaDupla([3,1,2],circular=circular); l.inserir(1,4); l.remover(0); l.ordenar()
    assert list(l)==[1,2,4] and list(reversed(l))==[4,2,1]
    assert l._fim.proximo is (l._inicio if circular else None)
    assert l._inicio.anterior is (l._fim if circular else None)
    while len(l): l.remover_fim()
    assert l._inicio is l._fim is None

def test_geometria():
    f=Figura('a',[(0,0),(2,0),(2,2),(0,2)])
    assert f.perimetro()==8
    f.transladar(1,2); f.escalar(2); assert f.perimetro()==16
    antes=list(f.vertices)
    with pytest.raises(ValueError): f.editar(1,antes[3])
    assert list(f.vertices)==antes

def test_cruzamento():
    with pytest.raises(ValueError): Figura('x',[(0,0),(2,2),(0,2),(2,0)])

def test_concatenar():
    a=Figura('a',[(0,0),(1,0),(1,1),(0,1)])
    b=Figura('b',[(2,0),(3,0),(3,1),(2,1)])
    c=a.concatenar(b,1,3,'c'); assert len(c.vertices)==8 and c.perimetro()==8

def test_sweep():
    a=Figura('a',[(0,0),(2,0),(2,2),(0,2)])
    a.sweep(0,[(0,0),(0,-1)]); assert len(a.vertices)==6 and a.perimetro()==10

def test_importar():
    assert ler_figuras('x,y\n0,0\n1,1\n\n2;2\n3;3')==[[(0,0),(1,1)],[(2,2),(3,3)]]
