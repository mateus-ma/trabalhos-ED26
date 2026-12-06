"""Interface de terminal do editor de figuras.

Uso (na raiz do repositório)::

    python -m aplicacoes.terminal_figuras                    # editor vazio
    python -m aplicacoes.terminal_figuras dados/figuras_exemplo.csv

Digite ``ajuda`` para ver os comandos. Pontos são escritos como ``x,y``
(sem espaços), por exemplo ``cria A fechada 0,0 1,0 1,1 0,1``. Índices de
vértices e arestas começam em 0; a aresta ``i`` liga o vértice ``i`` ao
``i+1`` (``mostra <nome>`` lista as duas coisas).

O terminal só traduz comandos em chamadas a :class:`EditorDeFiguras`; toda a
lógica (validação, concatenação, sweep, arquivos, desenho) fica no editor.
Um comando com erro mostra a mensagem e não altera nada.
"""
import shlex
import sys
from cmd import Cmd
from typing import List, Optional

from .editor_figuras import EditorDeFiguras
from .figura import FiguraInvalidaError
from .geometria import Ponto

AJUDA = """\
Comandos (pontos no formato x,y; índices a partir de 0):

  cria <nome> <fechada|aberta> x,y x,y ...    cria uma figura
  lista                                        figuras, tipo, vértices, perímetro e área
  mostra <nome>                                vértices e arestas numerados
  remove <nome>                                apaga a figura
  altera <nome> <i> <x> <y>                    move o vértice i para (x, y)
  translada <nome> <vx> <vy> [i [j]]           desloca a figura toda, o vértice i ou os vértices i..j
  escala <nome> <fator> [i [j]]                amplia/reduz em torno do centro dos vértices afetados
  concatena <a> <b> <i> <j> [novo] [--remove]  une a aresta i de a à aresta j de b (cria nova figura)
  sweep <nome> <i> x,y x,y ...                 desliza a aresta i pela trajetória dada
  perimetro <nome>                             perímetro da figura
  ordena                                       ordena a lista por perímetro
  desenha [nomes...]                           abre uma janela com as figuras (todas, se omitido)
  exporta <arquivo.svg|arquivo.png> [nomes...] grava o desenho em arquivo
  carrega <arquivo>                            lê figuras de .txt/.csv (nome; tipo; x,y; x,y; ...)
  salva <arquivo>                              grava as figuras no mesmo formato
  ajuda                                        esta lista
  sair                                         encerra
"""

ERROS = (ValueError, IndexError, LookupError, FiguraInvalidaError, OSError, RuntimeError)


class ErroDeComando(ValueError):
    """Comando com argumentos faltando ou mal escritos."""


def _ponto(texto: str) -> Ponto:
    partes = texto.strip("()").split(",")
    if len(partes) != 2:
        raise ErroDeComando(f"ponto mal formado {texto!r} (use x,y)")
    try:
        return Ponto(float(partes[0]), float(partes[1]))
    except ValueError:
        raise ErroDeComando(f"ponto mal formado {texto!r} (use x,y)") from None


def _numero(texto: str, nome: str) -> float:
    try:
        return float(texto)
    except ValueError:
        raise ErroDeComando(f"{nome} deve ser um número, não {texto!r}") from None


def _inteiro(texto: str, nome: str) -> int:
    try:
        return int(texto)
    except ValueError:
        raise ErroDeComando(f"{nome} deve ser um inteiro, não {texto!r}") from None


def _fmt(v: float) -> str:
    return f"{v:g}"


class TerminalDeFiguras(Cmd):
    intro = ("Editor de figuras planas. Digite 'ajuda' para ver os comandos "
             "e 'sair' para encerrar.")
    prompt = "figuras> "

    def __init__(self, editor: Optional[EditorDeFiguras] = None, stdin=None, stdout=None):
        super().__init__(stdin=stdin, stdout=stdout)
        if stdin is not None:
            self.use_rawinput = False
        self.editor = editor if editor is not None else EditorDeFiguras()

    # -- infraestrutura --------------------------------------------------------
    def _diz(self, texto: str = "") -> None:
        self.stdout.write(texto + "\n")

    def onecmd(self, linha: str) -> bool:
        try:
            return super().onecmd(linha)
        except ERROS as e:
            self._diz(f"erro: {e}")
            return False

    def emptyline(self) -> bool:          # linha vazia não repete o último comando
        return False

    def default(self, linha: str) -> bool:
        if linha.strip() == "EOF":
            self._diz()
            return True
        self._diz(f"comando desconhecido: {linha.split()[0]!r} (digite 'ajuda')")
        return False

    @staticmethod
    def _args(linha: str, minimo: int, uso: str) -> List[str]:
        # posix=False preserva as barras invertidas de caminhos do Windows;
        # aspas só servem para agrupar (caminhos com espaços) e são retiradas.
        try:
            args = [a.strip("\"'") for a in shlex.split(linha, posix=False)]
        except ValueError as e:
            raise ErroDeComando(str(e)) from None
        if len(args) < minimo:
            raise ErroDeComando(f"uso: {uso}")
        return args

    # -- ajuda e saída ---------------------------------------------------------------
    def do_ajuda(self, _linha: str) -> None:
        self._diz(AJUDA.rstrip())

    def do_help(self, linha: str) -> None:
        self.do_ajuda(linha)

    def do_sair(self, _linha: str) -> bool:
        return True

    do_EOF = do_sair

    # -- gestão --------------------------------------------------------------------------
    def do_cria(self, linha: str) -> None:
        uso = "cria <nome> <fechada|aberta> x,y x,y ..."
        args = self._args(linha, 3, uso)
        nome, tipo = args[0], args[1].lower()
        if tipo not in ("fechada", "aberta"):
            raise ErroDeComando(f"tipo deve ser 'fechada' ou 'aberta', não {args[1]!r}")
        fig = self.editor.cria(nome, [_ponto(t) for t in args[2:]], tipo == "fechada")
        self._diz(f"criada: {self._resumo(fig)}")

    def do_lista(self, _linha: str) -> None:
        if not len(self.editor):
            self._diz("(nenhuma figura)")
            return
        for nome in self.editor.nomes():
            self._diz("  " + self._resumo(self.editor.figura(nome)))

    def do_mostra(self, linha: str) -> None:
        nome = self._args(linha, 1, "mostra <nome>")[0]
        fig = self.editor.figura(nome)
        self._diz(self._resumo(fig))
        v = fig.vertices()
        self._diz("  vértices:")
        for k, p in enumerate(v):
            self._diz(f"    {k}: ({_fmt(p.x)}, {_fmt(p.y)})")
        self._diz("  arestas:")
        for k, (a, b) in enumerate(fig.arestas()):
            self._diz(f"    {k}: ({_fmt(a.x)}, {_fmt(a.y)}) -> ({_fmt(b.x)}, {_fmt(b.y)})")

    def do_remove(self, linha: str) -> None:
        nome = self._args(linha, 1, "remove <nome>")[0]
        self.editor.remove(nome)
        self._diz(f"removida: {nome}")

    def do_perimetro(self, linha: str) -> None:
        nome = self._args(linha, 1, "perimetro <nome>")[0]
        self._diz(f"perímetro de {nome}: {self.editor.perimetro(nome):.4g}")

    def do_ordena(self, _linha: str) -> None:
        self.editor.ordena_por_perimetro()
        self._diz("ordem: " + ", ".join(self.editor.nomes()))

    # -- edição --------------------------------------------------------------------------
    def do_altera(self, linha: str) -> None:
        args = self._args(linha, 4, "altera <nome> <i> <x> <y>")
        nome = args[0]
        self.editor.altera_vertice(nome, _inteiro(args[1], "i"),
                                   _numero(args[2], "x"), _numero(args[3], "y"))
        self._diz(f"alterada: {self._resumo(self.editor.figura(nome))}")

    def _intervalo_opcional(self, args: List[str]):
        i = _inteiro(args[0], "i") if len(args) > 0 else None
        j = _inteiro(args[1], "j") if len(args) > 1 else None
        return i, j

    def do_translada(self, linha: str) -> None:
        args = self._args(linha, 3, "translada <nome> <vx> <vy> [i [j]]")
        nome = args[0]
        i, j = self._intervalo_opcional(args[3:5])
        self.editor.transladar(nome, _numero(args[1], "vx"), _numero(args[2], "vy"), i, j)
        self._diz(f"transladada: {self._resumo(self.editor.figura(nome))}")

    def do_escala(self, linha: str) -> None:
        args = self._args(linha, 2, "escala <nome> <fator> [i [j]]")
        nome = args[0]
        i, j = self._intervalo_opcional(args[2:4])
        self.editor.escalar(nome, _numero(args[1], "fator"), i, j)
        self._diz(f"escalada: {self._resumo(self.editor.figura(nome))}")

    def do_concatena(self, linha: str) -> None:
        uso = "concatena <a> <b> <i> <j> [novo] [--remove]"
        args = self._args(linha, 4, uso)
        remove = "--remove" in args
        args = [a for a in args if a != "--remove"]
        if len(args) not in (4, 5):
            raise ErroDeComando(f"uso: {uso}")
        novo = args[4] if len(args) == 5 else None
        fig = self.editor.concatena(args[0], args[1], _inteiro(args[2], "i"),
                                    _inteiro(args[3], "j"), novo, remove)
        self._diz(f"criada: {self._resumo(fig)}")

    def do_sweep(self, linha: str) -> None:
        args = self._args(linha, 4, "sweep <nome> <i> x,y x,y ...")
        nome = args[0]
        self.editor.desliza_lado(nome, _inteiro(args[1], "i"), [_ponto(t) for t in args[2:]])
        self._diz(f"após o sweep: {self._resumo(self.editor.figura(nome))}")

    # -- apresentação e arquivos ------------------------------------------------------------
    def do_desenha(self, linha: str) -> None:
        nomes = self._args(linha, 0, "desenha [nomes...]") or None
        self._diz("abrindo a janela do desenho (feche-a para continuar)...")
        self.editor.desenha(nomes=nomes, indices=True)

    def do_exporta(self, linha: str) -> None:
        args = self._args(linha, 1, "exporta <arquivo.svg|arquivo.png> [nomes...]")
        caminho, nomes = args[0], args[1:] or None
        extensao = caminho.lower().rsplit(".", 1)[-1]
        if extensao == "svg":
            self.editor.exporta_svg(caminho, nomes)
        elif extensao == "png":
            self.editor.desenha(caminho, nomes, indices=True)
        else:
            raise ErroDeComando("a extensão do arquivo deve ser .svg ou .png")
        self._diz(f"gravado: {caminho}")

    def do_carrega(self, linha: str) -> None:
        caminho = self._args(linha, 1, "carrega <arquivo>")[0]
        n = self.editor.carrega_arquivo(caminho)
        self._diz(f"{n} figura(s) carregada(s) de {caminho}")

    def do_salva(self, linha: str) -> None:
        caminho = self._args(linha, 1, "salva <arquivo>")[0]
        self.editor.salva_arquivo(caminho)
        self._diz(f"{len(self.editor)} figura(s) gravada(s) em {caminho}")

    # -- formatação ---------------------------------------------------------------------------
    @staticmethod
    def _resumo(fig) -> str:
        tipo = "fechada" if fig.fechada else "aberta"
        texto = f"{fig.nome} ({tipo}, {len(fig)} vértices, perímetro {fig.perimetro():.4g}"
        if fig.fechada:
            texto += f", área {fig.area():.4g}"
        return texto + ")"


def main(argv: Optional[List[str]] = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    terminal = TerminalDeFiguras()
    for caminho in argv:
        terminal.onecmd(f'carrega "{caminho}"')
    terminal.cmdloop()


if __name__ == "__main__":       # pragma: no cover
    main()
