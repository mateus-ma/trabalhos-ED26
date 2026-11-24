"""Gera as imagens (concatenação e sweep) usadas no relatório.

Uso (na raiz do repositório):  python -m docs.gerar_figuras
"""
import os

from aplicacoes.editor_figuras import EditorDeFiguras

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(RAIZ, "docs", "figuras")
os.makedirs(DEST, exist_ok=True)

Q = [(0, 0), (1, 0), (1, 1), (0, 1)]

ed = EditorDeFiguras()
ed.cria("A", Q)
ed.cria("B", [(2, 0), (3, 0), (3, 1), (2, 1)])
ed.desenha(os.path.join(DEST, "concat_antes.png"), ["A", "B"])
ed.concatena("A", "B", 1, 3, "A+B")
ed.desenha(os.path.join(DEST, "concat_depois.png"), ["A+B"])

ed2 = EditorDeFiguras()
ed2.cria("q", Q)
ed2.desenha(os.path.join(DEST, "sweep_antes.png"), ["q"])
ed2.desliza_lado("q", 1, [(0, 0), (2, 0), (3, 2)])
ed2.desenha(os.path.join(DEST, "sweep_depois.png"), ["q"])
print("imagens em", DEST)
