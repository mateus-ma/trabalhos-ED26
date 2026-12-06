"""Utilitários compartilhados pelos testes."""
import unittest

from estruturas import ListaCircularDupla, ListaEncadeadaDupla


class Pessoa:
    """Item de dado com chave de busca (como no notebook do professor)."""

    def __init__(self, chave, nome, idade=0):
        self.chave, self.nome, self.idade = chave, nome, idade

    def __repr__(self):
        return f"Pessoa({self.chave}, {self.nome!r})"


def confere_invariantes(t: unittest.TestCase, lista) -> None:
    """Verifica ponteiros início/fim, encadeamento duplo e anel circular."""
    n = len(lista)
    if n == 0:
        t.assertIsNone(lista._inicio)
        t.assertIsNone(lista._fim)
        return
    no, ultimo, dados = lista._inicio, None, []
    for _ in range(n):
        dados.append(no.dado)
        ultimo, no = no, no.prox
    t.assertIs(ultimo, lista._fim, "fim não aponta para o último nó")
    t.assertEqual(dados, list(lista))
    if isinstance(lista, ListaCircularDupla):
        t.assertIs(lista._fim.prox, lista._inicio)
        t.assertIs(lista._inicio.ant, lista._fim)
    else:
        t.assertIsNone(lista._fim.prox)
    if isinstance(lista, ListaEncadeadaDupla):
        if not isinstance(lista, ListaCircularDupla):
            t.assertIsNone(lista._inicio.ant)
        no = lista._fim
        for _ in range(n - 1):
            no = no.ant
        t.assertIs(no, lista._inicio, "encadeamento reverso inconsistente")
        t.assertEqual(list(reversed(lista)), dados[::-1])
