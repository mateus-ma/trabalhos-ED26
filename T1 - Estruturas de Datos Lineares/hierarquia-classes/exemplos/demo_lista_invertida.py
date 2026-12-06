"""Demonstração da lista invertida: python -m exemplos.demo_lista_invertida"""
import os

from aplicacoes.lista_invertida import ListaInvertida

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
li = ListaInvertida()
li.indexa_arquivo(os.path.join(RAIZ, "dados", "texto_exemplo.txt"))
print(f"{len(li)} palavras distintas, {li.total_ocorrencias()} ocorrências\n")
for palavra in ("item", "lista", "fila", "inexistente"):
    print(f"{palavra!r:14} -> {[tuple(o) for o in li.ocorrencias(palavra)]}")
