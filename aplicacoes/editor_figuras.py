"""Editor de figuras planas: gerencia uma lista (dupla) de figuras.

Formato do arquivo .txt/.csv (uma figura por linha; ``#`` inicia comentário)::

    nome; tipo; x1,y1; x2,y2; x3,y3; ...

``tipo`` é ``fechada``, ``aberta`` ou ``auto`` (fechada se o último ponto for
igual ao primeiro). Decimais com ponto.
"""
from typing import Iterable, List, Optional, Sequence

from estruturas import ListaEncadeadaDupla

from .figura import Figura
from .geometria import Ponto


class EditorDeFiguras:
    def __init__(self) -> None:
        self._figuras = ListaEncadeadaDupla()      # chave = Figura.nome

    # -- gestão da lista ---------------------------------------------------
    def __len__(self) -> int:
        return len(self._figuras)

    def nomes(self) -> List[str]:
        return [f.nome for f in self._figuras]

    def figura(self, nome: str) -> Figura:
        return self._figuras.consulta_chave(nome)

    def cria(self, nome: str, pontos: Iterable, fechada: bool = True) -> Figura:
        if nome in self._figuras:
            raise ValueError(f"já existe figura chamada {nome!r}")
        fig = Figura(nome, pontos, fechada)
        self._figuras.insere_no_fim(fig)
        return fig

    def remove(self, nome: str) -> Figura:
        return self._figuras.remove_chave(nome)

    def perimetro(self, nome: str) -> float:
        return self.figura(nome).perimetro()

    def ordena_por_perimetro(self, reverso: bool = False) -> None:
        self._figuras.ordena(chave=lambda f: f.perimetro(), reverso=reverso)

    # -- edição (delegam à figura; o nome identifica o alvo) -----------------
    def transladar(self, nome, vx, vy, i=None, j=None) -> None:
        self.figura(nome).transladar(vx, vy, i, j)

    def escalar(self, nome, fator, i=None, j=None, centro=None) -> None:
        self.figura(nome).escalar(fator, i, j, centro)

    def altera_vertice(self, nome, i, x, y) -> None:
        self.figura(nome).altera_vertice(i, x, y)

    def desliza_lado(self, nome, i, trajetoria, simplificar=True) -> None:
        self.figura(nome).desliza_lado(i, trajetoria, simplificar)

    def concatena(self, nome_a, nome_b, i, j, nome_novo: Optional[str] = None,
                  remove_originais: bool = False) -> Figura:
        """Cria a figura concatenada e a acrescenta à lista.

        Tudo é verificado antes de qualquer mudança: se a concatenação ou o
        nome novo forem inválidos, a lista de figuras permanece intacta. Com
        ``remove_originais``, o nome novo pode reaproveitar o de uma original.
        """
        nova = self.figura(nome_a).concatena(self.figura(nome_b), i, j, nome_novo)
        liberados = {nome_a, nome_b} if remove_originais else set()
        if nova.nome in self._figuras and nova.nome not in liberados:
            raise ValueError(f"já existe figura chamada {nova.nome!r}")
        if remove_originais:
            self.remove(nome_a)
            if nome_b != nome_a:
                self.remove(nome_b)
        self._figuras.insere_no_fim(nova)
        return nova

    # -- arquivos --------------------------------------------------------------
    def carrega_arquivo(self, caminho: str, encoding: str = "utf-8") -> int:
        """Cria figuras a partir do arquivo; devolve quantas foram criadas."""
        criadas = 0
        with open(caminho, encoding=encoding) as f:
            for num, linha in enumerate(f, start=1):
                linha = linha.split("#", 1)[0].strip()
                if not linha:
                    continue
                try:
                    nome, tipo, pontos = self._interpreta_linha(linha)
                    if tipo == "auto":
                        fechada = len(pontos) > 1 and pontos[0] == pontos[-1]
                    else:
                        fechada = tipo == "fechada"
                    self.cria(nome, pontos, fechada)
                except ValueError as e:
                    raise ValueError(f"{caminho}, linha {num}: {e}") from e
                criadas += 1
        return criadas

    @staticmethod
    def _interpreta_linha(linha: str):
        campos = [c.strip() for c in linha.split(";") if c.strip()]
        if len(campos) < 3:
            raise ValueError("esperado 'nome; tipo; x,y; x,y; ...'")
        nome, tipo = campos[0], campos[1].lower()
        if tipo not in ("fechada", "aberta", "auto"):
            raise ValueError(f"tipo desconhecido {tipo!r}")
        pontos = []
        for c in campos[2:]:
            partes = c.split(",")
            if len(partes) != 2:
                raise ValueError(f"ponto mal formado {c!r}")
            pontos.append(Ponto(float(partes[0]), float(partes[1])))
        return nome, tipo, pontos

    def salva_arquivo(self, caminho: str, encoding: str = "utf-8") -> None:
        with open(caminho, "w", encoding=encoding) as f:
            for fig in self._figuras:
                pts = "; ".join(f"{p.x:g},{p.y:g}" for p in fig.pontos)
                f.write(f"{fig.nome}; {'fechada' if fig.fechada else 'aberta'}; {pts}\n")

    # -- apresentação ------------------------------------------------------------
    def _selecionadas(self, nomes: Optional[Sequence[str]]) -> List[Figura]:
        if nomes is None:
            return list(self._figuras)
        return [self.figura(n) for n in nomes]

    def svg(self, nomes: Optional[Sequence[str]] = None, largura: int = 640) -> str:
        """Desenho em SVG (sem dependências); y cresce para cima como na matemática."""
        figs = self._selecionadas(nomes)
        pts = [p for f in figs for p in f.pontos]
        if not pts:
            return '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"/>'
        xmin, xmax = min(p.x for p in pts), max(p.x for p in pts)
        ymin, ymax = min(p.y for p in pts), max(p.y for p in pts)
        dx, dy = max(xmax - xmin, 1e-9), max(ymax - ymin, 1e-9)
        margem = 30
        esc = (largura - 2 * margem) / max(dx, dy)
        w = int(dx * esc + 2 * margem)
        h = int(dy * esc + 2 * margem)

        def tela(p: Ponto):
            return margem + (p.x - xmin) * esc, margem + (ymax - p.y) * esc

        cores = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf"]
        partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                  f'viewBox="0 0 {w} {h}">',
                  f'<rect width="{w}" height="{h}" fill="white"/>']
        for k, f in enumerate(figs):
            cor = cores[k % len(cores)]
            lista = " ".join("%.2f,%.2f" % tela(p) for p in f.pontos)
            if f.fechada:
                partes.append(f'<polygon points="{lista}" fill="{cor}" fill-opacity="0.15" '
                              f'stroke="{cor}" stroke-width="2"/>')
            else:
                partes.append(f'<polyline points="{lista}" fill="none" stroke="{cor}" '
                              f'stroke-width="2"/>')
            for p in f.pontos:
                x, y = tela(p)
                partes.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="{cor}"/>')
            x0, y0 = tela(f.pontos[0])
            partes.append(f'<text x="{x0 + 6:.1f}" y="{y0 - 6:.1f}" '
                          f'font-size="12" fill="{cor}">{f.nome}</text>')
        partes.append("</svg>")
        return "\n".join(partes)

    def exporta_svg(self, caminho: str, nomes: Optional[Sequence[str]] = None) -> None:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(self.svg(nomes))

    def desenha(self, arquivo: Optional[str] = None,
                nomes: Optional[Sequence[str]] = None, indices: bool = False) -> None:
        """Desenha na tela (ou salva em ``arquivo``) com matplotlib, se instalado.

        Para gravar em arquivo usa uma ``matplotlib.figure.Figure`` avulsa, sem
        ``pyplot`` e sem trocar o backend: assim, depois de salvar um PNG, o
        desenho na tela continua funcionando na mesma sessão. Com ``indices``,
        cada vértice é rotulado com sua posição (útil para escolher arestas).
        """
        figs = self._selecionadas(nomes)
        try:
            if arquivo:
                from matplotlib.figure import Figure as FiguraMpl
                fig = FiguraMpl()
                ax = fig.add_subplot()
            else:
                import matplotlib.pyplot as plt
                fig, ax = plt.subplots()
        except ImportError as e:    # pragma: no cover
            raise RuntimeError("matplotlib não instalado; use exporta_svg()") from e
        for f in figs:
            xs = [p.x for p in f.pontos]
            ys = [p.y for p in f.pontos]
            if f.fechada:
                xs, ys = xs + xs[:1], ys + ys[:1]
            linha, = ax.plot(xs, ys, marker="o", label=f.nome)
            if indices:
                for k, p in enumerate(f.pontos):
                    ax.annotate(str(k), (p.x, p.y), xytext=(4, 4), textcoords="offset points",
                                fontsize=8, color=linha.get_color())
        ax.set_aspect("equal")
        ax.grid(True, alpha=0.3)
        if figs:
            ax.legend()
        if arquivo:
            fig.savefig(arquivo, dpi=120)
        else:                        # pragma: no cover
            plt.show()
