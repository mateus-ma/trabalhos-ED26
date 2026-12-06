"""Demonstração do editor de figuras: python -m exemplos.demo_editor_figuras
Gera SVGs em ./saida/ (figuras, concatenação, sweep e edição)."""
import os

from aplicacoes.editor_figuras import EditorDeFiguras

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, "saida")
os.makedirs(SAIDA, exist_ok=True)

ed = EditorDeFiguras()
print(ed.carrega_arquivo(os.path.join(RAIZ, "dados", "figuras_exemplo.csv")), "figuras carregadas")
for nome in ed.nomes():
    print(f"  {nome:10} perímetro = {ed.perimetro(nome):.3f}")

ed.exporta_svg(os.path.join(SAIDA, "figuras.svg"))

# Figura 1: concatenação de dois quadrados -> retângulo de 8 vértices
ret = ed.concatena("quadradoA", "quadradoB", 1, 3, "retangulo")
print(f"\nconcatenação: {len(ret)} vértices, perímetro {ret.perimetro():.1f}")
ed.exporta_svg(os.path.join(SAIDA, "concatenacao.svg"), ["retangulo"])

# Figura 2: sweep do lado direito de um quadrado por uma trajetória em duas etapas
ed.cria("quadradoC", [(0, 0), (1, 0), (1, 1), (0, 1)])
ed.desliza_lado("quadradoC", 1, [(0, 0), (2, 0), (3, 2)])
print(f"sweep: {len(ed.figura('quadradoC'))} vértices, área {ed.figura('quadradoC').area():.1f}")
ed.exporta_svg(os.path.join(SAIDA, "sweep.svg"), ["quadradoC"])

ed.transladar("triangulo", 0, 4)
ed.escalar("triangulo", 1.5)
ed.exporta_svg(os.path.join(SAIDA, "editado.svg"))
print("SVGs gravados em", SAIDA)
