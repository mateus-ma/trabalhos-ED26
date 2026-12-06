import pytest
from estruturas.lista_simples import ListaSimples
from estruturas.estrutura_linear import EstruturaLinear
from aplicacoes.indice_invertido import IndiceInvertido

def test_operacoes():
    l = ListaSimples([1,3]); l.inserir(1,2); l.inserir_inicio(0)
    assert list(l)==[0,1,2,3]
    assert l.remover_fim()==3 and l.remover_inicio()==0
    l.atualizar(0,5); assert list(l)==[5,2]
    l.remover(1); l.remover(0); l.inserir_fim(7)
    assert list(l)==[7]

def test_transferencia():
    a,b=ListaSimples([1,4]),ListaSimples([2,3]); a.inserir_lista(1,b)
    assert list(a)==[1,2,3,4] and not len(b)
    b=a.separar_chave(3); assert list(a)==[1,2] and list(b)==[3,4]
    a.concatenar(b); assert list(a)==[1,2,3,4] and not len(b)
    b=a.separar(0); assert not len(a) and list(b)==[1,2,3,4]
    a.concatenar(b); assert a.consultar_fim()==4

def test_capacidade():
    a,b=ListaSimples([1],capacidade=1),ListaSimples([2])
    with pytest.raises(OverflowError): a.concatenar(b)
    assert list(a)==[1] and list(b)==[2]
    with pytest.raises(ValueError): a.concatenar(a)

@pytest.mark.parametrize('dados',[[],[1],[3,2,1],[2,1,2,0]])
def test_ordenacao(dados):
    a,b=ListaSimples(dados),ListaSimples(dados)
    EstruturaLinear.ordenar(a); b.ordenar()
    assert list(a)==list(b)==sorted(dados)

def test_ordenacao_sem_acesso_indexado(monkeypatch):
    a=ListaSimples([4,3,2,1])
    def falha(*args): raise AssertionError('Acesso indexado')
    monkeypatch.setattr(a,'_no',falha)
    a.ordenar(); assert list(a)==[1,2,3,4]

def test_indice():
    i=IndiceInvertido('A casa, é bonita!\nA CASA é grande.')
    assert list(i.consultar('Casa'))==[(1,2),(2,2)]
    with pytest.raises(KeyError): i.consultar('ausente')
