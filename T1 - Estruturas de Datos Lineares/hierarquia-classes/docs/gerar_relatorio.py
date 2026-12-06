"""Gera os três PDFs da entrega a partir do mesmo conteúdo:

  docs/folha_rosto.pdf         só a folha de rosto (cada integrante posta a sua no AVA)
  docs/relatorio.pdf           só o relatório (análise crítica + post-mortem de IA), sem folha de rosto
  docs/relatorio_completo.pdf  folha de rosto seguida do relatório (conferência / entrega conjunta)

O relatório é numerado a partir de 1 nos dois arquivos que o contêm; a folha de rosto não é numerada.

Uso (na raiz do repositório, com requirements-dev.txt instalado):  python -m docs.gerar_relatorio
"""
import ast
import os
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

# ------------------------------------------------- DADOS DA FOLHA DE ROSTO
UNIVERSIDADE = "Universidade Federal do Rio de Janeiro"
DISCIPLINA = "Top. Ciência de Dados: Estrutura de Dados"
SEMESTRE = "2026.2"
PROFESSOR = "Milton R. Ramirez"
AVALIACAO = "Tarefa 05"
TITULO = "Hierarquia de Classes de Estruturas de Dados Lineares"
CIDADE = "Rio de Janeiro"
ANO = "2026"
INTEGRANTES = [            # (nome completo, DRE)
    ("Gabriel de Souza Machado González", "120066108"),
    ("Mateus Fernandes Santos", "123224894"),
    ("Ramon Silva Ramirez", "111205591"),
    ("Zico Costa", "124011595"),
]
LINK_REPOSITORIO = "https://github.com/mateus-ma/trabalhos-ED26"
# -----------------------------------------------------------------------------

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(RAIZ, "docs", "evidencias")
V0 = os.path.join(EVID, "v0_codigo_bruto_ia")
FIGS = os.path.join(RAIZ, "docs", "figuras")
SAIDA_ROSTO = os.path.join(RAIZ, "docs", "folha_rosto.pdf")
SAIDA_RELATORIO = os.path.join(RAIZ, "docs", "relatorio.pdf")
SAIDA_COMPLETO = os.path.join(RAIZ, "docs", "relatorio_completo.pdf")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceBefore=14, spaceAfter=6)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=4)
P = ParagraphStyle("P", parent=ss["BodyText"], fontSize=9.6, leading=13, spaceAfter=5)
PC = ParagraphStyle("PC", parent=P, alignment=TA_CENTER)
CEL = ParagraphStyle("CEL", parent=P, fontSize=8.2, leading=10.2, spaceAfter=0)
CODE = ParagraphStyle("CODE", fontName="Courier", fontSize=7.4, leading=9.2,
                      backColor=colors.HexColor("#f3f3f3"), borderPadding=4, spaceAfter=8)
CAPA_T = ParagraphStyle("CAPA_T", parent=ss["Title"], fontSize=19, leading=24)
# Folha de rosto (modelo: serifada, centralizada, tabela sem grade)
CAPA_UNI = ParagraphStyle("CAPA_UNI", fontName="Times-Bold", fontSize=13, leading=17, alignment=TA_CENTER,
                          spaceAfter=8)
CAPA_DISC = ParagraphStyle("CAPA_DISC", fontName="Times-Roman", fontSize=12, leading=16, alignment=TA_CENTER,
                           spaceAfter=4)
CAPA_PROF = ParagraphStyle("CAPA_PROF", fontName="Times-Roman", fontSize=10.5, leading=14, alignment=TA_CENTER)
CAPA_AVAL = ParagraphStyle("CAPA_AVAL", fontName="Times-Bold", fontSize=18, leading=24, alignment=TA_CENTER,
                           spaceAfter=6)
CAPA_TEMA = ParagraphStyle("CAPA_TEMA", fontName="Times-Bold", fontSize=16, leading=21, alignment=TA_CENTER)
CAPA_SEC = ParagraphStyle("CAPA_SEC", fontName="Times-Bold", fontSize=12, leading=16, alignment=TA_CENTER,
                          spaceAfter=10)
CAPA_CEL = ParagraphStyle("CAPA_CEL", fontName="Times-Roman", fontSize=11, leading=14)
CAPA_CEL_D = ParagraphStyle("CAPA_CEL_D", parent=CAPA_CEL, alignment=TA_RIGHT)
CAPA_REPO = ParagraphStyle("CAPA_REPO", fontName="Times-Roman", fontSize=10.5, leading=14, alignment=TA_CENTER)


def p(texto, estilo=P):
    return Paragraph(texto, estilo)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def codigo(txt):
    return Preformatted(txt.rstrip("\n"), CODE)


def tabela(linhas, larguras, cabecalho=True):
    dados = [[p(c, CEL) if isinstance(c, str) else c for c in linha] for linha in linhas]
    t = Table(dados, colWidths=[w * cm for w in larguras], repeatRows=1 if cabecalho else 0)
    est = [("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
           ("VALIGN", (0, 0), (-1, -1), "TOP"),
           ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if cabecalho:
        est.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dde6f0")))
    t.setStyle(TableStyle(est))
    return t


def trecho_v0(arquivo, funcao):
    """Texto bruto de uma função/método do snapshot v0 (código antes de qualquer correção)."""
    caminho = os.path.join(V0, arquivo)
    fonte = open(caminho, encoding="utf-8").read()
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == funcao:
            linhas = fonte.splitlines()[no.lineno - 1:no.end_lineno]
            recuo = len(linhas[0]) - len(linhas[0].lstrip())
            return "\n".join(l[recuo:] for l in linhas)
    raise KeyError(funcao)


def prompts_registrados(arquivo):
    """Prompts de um registro em docs/evidencias (log_de_prompts_*.md), texto literal.

    Cada entrada começa num título ``## ...`` com o número do prompt; o texto é o
    primeiro bloco cercado (``` ou ~~~~) da entrada. Devolve {número: (título, texto)}.
    """
    prompts, atual, cerca, linhas = {}, None, None, []
    for linha in open(os.path.join(EVID, arquivo), encoding="utf-8").read().splitlines():
        if cerca:
            if linha.strip() == cerca:
                if atual is not None and atual not in prompts:
                    prompts[atual] = (titulo, "\n".join(linhas))
                cerca = None
            else:
                linhas.append(linha)
        elif linha.startswith("```") or linha.startswith("~~~~"):
            cerca, linhas = linha[:4] if linha.startswith("~~~~") else "```", []
        elif linha.startswith("## "):
            m = re.search(r"\d+", linha)
            atual, titulo = (int(m.group()) if m else None), linha[3:].strip()
    return prompts


def literal(texto, largura=100):
    """Prompt literal para bloco de código, quebrado na largura da página (sem alterar o texto)."""
    return "\n".join(textwrap.fill(l, largura) if l else "" for l in texto.splitlines())


def resumo_execucao(nome):
    txt = open(os.path.join(EVID, nome), encoding="utf-8").read()
    ran = re.search(r"Ran (\d+) tests", txt).group(1)
    fails = re.findall(r"^(?:FAIL|ERROR): (\w+) \(([\w.]+)\)", txt, re.M)
    return int(ran), fails, ("FAILED" in txt)


def rodape_relatorio(paginas_antes):
    """Rodapé do relatório; ``paginas_antes`` desconta a folha de rosto na numeração."""
    def desenha(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(2 * cm, 1.2 * cm, "MAE014 - Tarefa 05 - Relatório de Análise Crítica")
        canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"pág. {doc.page - paginas_antes}")
        canvas.restoreState()
    return desenha


def rodape_capa(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 12)
    canvas.drawCentredString(A4[0] / 2, 3.0 * cm, CIDADE)
    canvas.drawCentredString(A4[0] / 2, 2.4 * cm, ANO)
    canvas.restoreState()


def folha_de_rosto():
    """Flowables da folha de rosto (uma página, sem numeração)."""
    linhas_int = [[p("<b>Nome completo</b>", CAPA_CEL), p("<b>DRE</b>", CAPA_CEL_D)]] + \
                 [[p(esc(n), CAPA_CEL), p(esc(d), CAPA_CEL_D)] for n, d in INTEGRANTES]
    t_int = Table(linhas_int, colWidths=[11 * cm, 4 * cm])
    t_int.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#999999")),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 6), ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
    ]))
    return [Spacer(1, 0.6 * cm),
            p(esc(UNIVERSIDADE.upper()), CAPA_UNI),
            p(esc(f"{DISCIPLINA} — {SEMESTRE}"), CAPA_DISC),
            p(esc(f"Professor: {PROFESSOR}"), CAPA_PROF),
            Spacer(1, 4.2 * cm),
            p(esc(AVALIACAO.upper()), CAPA_AVAL),
            p(esc(TITULO), CAPA_TEMA),
            Spacer(1, 3.0 * cm),
            p("Integrantes", CAPA_SEC),
            t_int,
            Spacer(1, 1.2 * cm),
            p("<b>Repositório:</b> " + esc(LINK_REPOSITORIO), CAPA_REPO)]


def corpo():
    """Flowables do relatório (seções 1 a 10), sem folha de rosto."""
    n_v1, _, _ = resumo_execucao("execucao_02_suite_final_v1.txt")
    n_atual, falhas_atual, _ = resumo_execucao("execucao_04_suite_atual.txt")
    assert not falhas_atual, "a execução registrada da suíte atual tem falhas"
    n_v0, falhas_v0, _ = resumo_execucao("execucao_01_suite_atual_contra_codigo_bruto_v0.txt")
    s = []

    # ============================================================ 1. INTRODUÇÃO
    s += [p("1. Introdução", H1),
          p("A tarefa consiste em implementar, em uma linguagem orientada a objetos, uma hierarquia de classes de "
            "estruturas de dados lineares com pelo menos uma classe abstrata e as subclasses lista encadeada simples, "
            "lista encadeada dupla, fila simples (<i>queue</i>) e fila dupla (<i>deque</i>), e usá-la para resolver três "
            "problemas. A classe abstrata deve reunir as operações comuns: comprimento, teste de estrutura vazia "
            "(<i>underflow</i>) e cheia (<i>overflow</i>), construção a partir de <i>iterators</i>, inserção, atualização, "
            "remoção e consulta por posição e por chave, consulta da próxima ocorrência de uma chave, troca de itens em "
            "posições sucessivas e uma ordenação baseada em trocas. A lista simples deve oferecer ainda concatenação, "
            "separação e inserção de uma lista entre dois nós de outra."),
          p("Os problemas são: (i) uma <b>lista invertida</b> das palavras de um arquivo de texto, construída como lista "
            "simples de listas simples; (ii) um <b>editor de figuras planas</b> sobre listas duplas (incluindo a lista "
            "circular duplamente encadeada), com perímetro, translação, escala, concatenação e deslizamento de lado "
            "(<i>sweep</i>); e (iii) a <b>fila do bandejão</b>, que estima e atualiza o horário de retirada de cada usuário. "
            "A implementação foi feita em Python, usando apenas a biblioteca padrão no núcleo. As seções 2 e 3 descrevem a "
            "hierarquia e o custo das operações; as seções 4 a 6, as aplicações; a seção 7, os testes; a seção 8, os "
            "problemas e as limitações observados; a seção 9 conclui; e a seção 10 apresenta o post-mortem do uso de IA.")]

    # ============================================================ 2. HIERARQUIA
    s += [p("2. Hierarquia de classes e organização dos módulos", H1),
          p("A decisão central de projeto foi concentrar <b>toda a lógica de nós e ponteiros em um único lugar</b> e "
            "manter as classes concretas pequenas, de modo que lista simples, lista dupla, lista circular, fila e deque "
            "compartilhem o mesmo código e o mesmo conjunto de testes."),
          codigo("EstruturaLinear (ABC)          base.py      API comum: validacoes, chave, cursor, troca, ordena\n"
                 " +- ListaEncadeada (ABC)       listas.py    ligar/desligar nos, concatena, separa, insere lista\n"
                 "     +- ListaEncadeadaSimples  listas.py    prox\n"
                 "     |    +- Fila              filas.py     enfileira / desenfileira (FIFO)\n"
                 "     +- ListaEncadeadaDupla    listas.py    prox + ant\n"
                 "          +- Deque             filas.py     4 operacoes de extremidade em O(1)\n"
                 "          +- ListaCircularDupla listas.py   fim.prox = inicio, inicio.ant = fim"),
          p("<b>Classe abstrata.</b> <font face='Courier'>EstruturaLinear</font> implementa, uma única vez, todas as "
            "operações pedidas (comprimento, vazia/cheia, construção a partir de iterators, inserção, atualização, "
            "remoção, consulta, <font face='Courier'>troca</font> e ordenação por bolha). Ela só exige seis "
            "primitivas (<font face='Courier'>_no_posicao</font>, <font face='Courier'>_insere_posicao</font>, "
            "<font face='Courier'>_remove_posicao</font>, <font face='Courier'>_nos</font>, "
            "<font face='Courier'>_primeiro_no</font>, <font face='Courier'>_inicializa_armazenamento</font>), segundo o "
            "padrão <i>Template Method</i>. <font face='Courier'>ListaEncadeada</font> implementa essas primitivas "
            "sobre um único método de religação, <font face='Courier'>_encadeia_entre(ant, primeiro, ultimo, post)</font>, "
            "que serve para inserir um nó, inserir uma lista inteira (<font face='Courier'>insere_lista</font>) ou "
            "concatenar; a única diferença real entre lista simples e dupla é o método <font face='Courier'>_liga(a, b)</font>. "
            "Fila e deque são subclasses das listas, como o enunciado permite, e acrescentam a interface FIFO."),
          p("<b>Interface.</b> Posições são 0-based e, fora do intervalo, lançam "
            "<font face='Courier'>PosicaoInvalidaError</font> (também um <font face='Courier'>IndexError</font>); chaves "
            "ausentes lançam <font face='Courier'>ChaveNaoEncontradaError</font> (também um "
            "<font face='Courier'>LookupError</font>). A chave de um item é o atributo <font face='Courier'>chave</font>, se "
            "existir, ou o próprio item. Onde o enunciado admite dois comportamentos (\"lançar exceção <i>ou</i> inserir no "
            "fim / não fazer nada\"), a escolha é feita pelo chamador com o parâmetro <font face='Courier'>se_ausente=</font>. "
            "\"Consultar\" devolve uma referência ao item; \"recuperar\" o remove e o devolve. O operador "
            "<font face='Courier'>[]</font>, <font face='Courier'>iter</font>, <font face='Courier'>reversed</font> e "
            "<font face='Courier'>in</font> (por chave) estão disponíveis. A capacidade é opcional "
            "(<font face='Courier'>capacidade=</font>), o que dá sentido a \"cheia/overflow\" em estruturas que, em "
            "Python, seriam ilimitadas. O cursor de <font face='Courier'>consulta_proxima</font> é invalidado por qualquer "
            "modificação da estrutura (contador de versão).")]

    # ============================================================ 3. ROTINAS
    s += [p("3. Descrição das rotinas e complexidades", H1),
          p("n = comprimento da lista; i = posição; m = comprimento da outra lista. A lista simples guarda ponteiros "
            "de início <b>e fim</b>, e a dupla percorre a partir da extremidade mais próxima. Espaço: O(n) nós "
            "(1 referência de encadeamento por nó na simples; 2 na dupla) e O(1) auxiliar, exceto onde indicado."),
          tabela([
              ["Operação", "Simples", "Dupla / Circular", "Observação"],
              ["comprimento, vazia, cheia", "O(1)", "O(1)", "contador mantido"],
              ["insere no início / no fim", "O(1)", "O(1)", "ponteiros inicio e fim"],
              ["insere na posição i", "O(i)", "O(min(i, n-i))", "percurso até o vizinho"],
              ["insere antes/depois da chave", "O(n)", "O(n)", "busca linear + inserção"],
              ["atualiza posição / chave", "O(i) / O(n)", "O(min(i,n-i)) / O(n)", ""],
              ["remove do início", "O(1)", "O(1)", ""],
              ["remove do fim", "<b>O(n)</b>", "O(1)", "simples precisa do anterior"],
              ["remove posição / chave", "O(i) / O(n)", "O(min(i,n-i)) / O(n)", ""],
              ["consulta início / fim", "O(1)", "O(1)", ""],
              ["consulta posição / chave", "O(i) / O(n)", "O(min(i,n-i)) / O(n)", "1ª ocorrência"],
              ["consulta_proxima(k)", "O(n) pior caso", "O(n) pior caso", "retoma da última posição"],
              ["troca(i)", "O(i)", "O(min(i,n-i))", "troca os dados dos nós i, i+1"],
              ["ordena (bolha)", "O(n<super>2</super>) / O(n) melhor", "idem", "estável, O(1) de espaço, sem reposicionar por índice"],
              ["concatena (move nós)", "O(1)", "O(1)", "<i>copiar=True</i>: O(m) tempo e espaço"],
              ["separa na posição / chave", "O(i) / O(n)", "O(min(i,n-i)) / O(n)", "duas listas, sem copiar nós"],
              ["insere lista L1 em L2", "O(i)", "O(min(i,n-i))", "+ O(1) para religar"],
              ["Fila: enfileira / desenfileira", "O(1) / O(1)", "-", "frente e fim"],
              ["Deque: 4 extremidades", "-", "O(1) cada", "só a dupla permite remover no fim em O(1)"],
              ["iteração / reversed", "O(n) / O(n) e espaço O(n)", "O(n) / O(n), espaço O(1)", "reversed na simples materializa lista"],
          ], [4.6, 3.6, 3.9, 4.9]),
          Spacer(1, 4),
          p("<b>Medições.</b> O script <font face='Courier'>exemplos/benchmark.py</font> confirma as tendências "
            "(saída completa em <font face='Courier'>docs/evidencias/benchmark.txt</font>; os tempos absolutos dependem da "
            "máquina): 200 acessos à posição n-2 de uma lista com 8000 itens custaram ~21 ms na simples contra ~0,05 ms "
            "na dupla; a ordenação por bolha de 200, 400 e 800 itens levou ~2, ~8 e ~33 ms (crescimento quadrático) e "
            "apenas ~0,02-0,06 ms quando a lista já estava ordenada (melhor caso linear); enfileirar e desenfileirar "
            "20, 40 e 80 mil itens cresceu de forma linear (~13, ~27, ~54 ms).")]

    # ============================================================ 4. LISTA INVERTIDA
    s += [p("4. Aplicação: lista invertida (lista simples de listas simples)", H1),
          p("<font face='Courier'>ListaInvertida</font> mantém uma <font face='Courier'>ListaEncadeadaSimples</font> de "
            "<font face='Courier'>EntradaDoIndice</font>; cada entrada guarda a palavra e uma "
            "<font face='Courier'>ListaEncadeadaSimples</font> de <font face='Courier'>Ocorrencia(linha, posicao)</font>, "
            "ambas numeradas a partir de 1. As palavras são normalizadas com <i>casefold</i> (\"Casa\" = \"casa\"), mas "
            "os <b>acentos são preservados</b> (\"é\" e \"e\" são palavras distintas, comportamento fixado em teste). O "
            "arquivo é lido linha a linha, sem ser carregado inteiro na memória."),
          p("<b>Complexidade.</b> Com N palavras no texto e V palavras distintas, a indexação é O(N·V), porque cada "
            "palavra exige uma busca linear na lista de palavras (as ocorrências são acrescentadas no fim em O(1)); "
            "a consulta \"onde aparece a palavra w?\" custa O(V + k), com k ocorrências. A opção "
            "<font face='Courier'>usar_hash=True</font> acrescenta um dicionário auxiliar e reduz a indexação a O(N) "
            "esperado, sem alterar o resultado: com N = 8000 palavras e V = 2000, o tempo caiu de ~770 ms para ~8,5 ms. "
            "A estrutura exigida pelo enunciado continua sendo a lista de listas; o dicionário é apenas um índice "
            "de acesso. O espaço é O(N) nós de ocorrência mais O(V) entradas.")]

    # ============================================================ 5. EDITOR
    s += [p("5. Aplicação: editor de figuras planas", H1),
          p("Cada <font face='Courier'>Figura</font> guarda seus vértices em uma lista duplamente encadeada: "
            "<font face='Courier'>ListaCircularDupla</font> para figuras <b>fechadas</b> (o último vértice liga ao primeiro, "
            "sem repetir o ponto) e <font face='Courier'>ListaEncadeadaDupla</font> para figuras <b>abertas</b>. A convenção "
            "\"último ponto igual ao primeiro\" do enunciado é reconhecida na leitura (<i>tipo auto</i>). O "
            "<font face='Courier'>EditorDeFiguras</font> gerencia a lista de figuras (também uma lista dupla, com chave = nome): "
            "criar, remover, calcular perímetro, ordenar por perímetro, carregar e salvar .txt/.csv "
            "(<font face='Courier'>nome; tipo; x,y; x,y; ...</font>, com erros indicando a linha) e desenhar (SVG sem "
            "dependências ou matplotlib, na tela ou em arquivo)."),
          p("<b>Uso pelo terminal.</b> O editor pode ser usado sem escrever código por meio de uma interface de linha de "
            "comando (<font face='Courier'>python -m aplicacoes.terminal_figuras [arquivo.csv]</font>, construída sobre o "
            "módulo <font face='Courier'>cmd</font> da biblioteca padrão). Os comandos traduzem-se diretamente em chamadas ao "
            "<font face='Courier'>EditorDeFiguras</font>: <font face='Courier'>cria A fechada 0,0 1,0 1,1 0,1</font>, "
            "<font face='Courier'>mostra</font> (vértices e arestas numerados, para escolher o lado a concatenar ou deslizar), "
            "<font face='Courier'>altera</font>, <font face='Courier'>translada</font>, <font face='Courier'>escala</font>, "
            "<font face='Courier'>concatena</font>, <font face='Courier'>sweep</font>, <font face='Courier'>desenha</font> "
            "(janela com os índices dos vértices), <font face='Courier'>exporta</font> (SVG ou PNG), "
            "<font face='Courier'>carrega</font> e <font face='Courier'>salva</font>. Um comando inválido apenas mostra a "
            "mensagem de erro e não altera nenhuma figura."),
          p("<b>Validação.</b> O enunciado pede garantir que o percurso \"não tenha linhas se cruzando\". A solução "
            "<b>rejeita</b> a figura (<font face='Courier'>FiguraInvalidaError</font>) em vez de reordenar pontos, testando "
            "cruzamentos, toques, sobreposição colinear e arestas de comprimento zero em O(n<super>2</super>). Toda edição "
            "valida o resultado <i>antes</i> de aplicá-lo, de modo que uma edição inválida deixa a figura intacta. O mesmo "
            "vale para a lista de figuras: a concatenação que substitui as originais só as remove depois de verificar a "
            "figura nova e o nome dela."),
          p("<b>Edições.</b> <i>Translação</i> e <i>escala</i> (fator &gt; 0, em torno do centro dos vértices afetados ou de um "
            "centro dado) aceitam um vértice, uma subsequência consecutiva (i..j) ou a figura toda; há também "
            "<font face='Courier'>altera_vertice</font>. A <i>concatenação</i> (Figura 1 do enunciado) apaga a aresta "
            "(i, i+1) de uma figura e a aresta (j, j+1) da outra e liga as extremidades correspondentes, percorrendo a "
            "segunda figura no sentido inverso se as orientações diferirem. Dois quadrados unitários lado a lado geram o "
            "retângulo de 8 vértices, perímetro 8 e área 3 (Figura 1); com quadrados desalinhados, como no enunciado, as "
            "arestas de ligação ficam inclinadas e o resultado continua tendo 8 vértices."),
          KeepTogether([
              Table([[Image(os.path.join(FIGS, "concat_antes.png"), 5.6 * cm, 4.2 * cm),
                      Image(os.path.join(FIGS, "concat_depois.png"), 5.6 * cm, 4.2 * cm)]],
                    colWidths=[6.0 * cm] * 2),
              p("<b>Figura 1.</b> Concatenação de dois quadrados unitários: antes (esquerda) e depois (direita).", PC)]),
          Spacer(1, 4),
          p("<b>Deslizamento de lado (sweep).</b> O enunciado define o sweep como deslocar um lado ao longo de uma "
            "trajetória, criando os vértices necessários para que os lados da figura acompanhem o caminho (Figura 2 do "
            "enunciado). Na implementação (<font face='Courier'>Figura.desliza_lado(i, trajetoria)</font>), a aresta "
            "(v<sub>i</sub>, v<sub>i+1</sub>) se comporta como um segmento rígido transladado <b>sem rotação</b> ao longo "
            "da trajetória [t<sub>0</sub>, t<sub>1</sub>, ..., t<sub>k</sub>]: no passo m ela está deslocada pelo vetor "
            "<b>acumulado</b> d<sub>m</sub> = t<sub>m</sub> - t<sub>0</sub> e, por ser apenas transladada, mantém "
            "comprimento e direção em todas as posições. A extremidade v<sub>i</sub> percorre os pontos "
            "v<sub>i</sub> + d<sub>1</sub>, ..., v<sub>i</sub> + d<sub>k</sub>, e a extremidade v<sub>i+1</sub> percorre "
            "v<sub>i+1</sub> + d<sub>k</sub>, ..., v<sub>i+1</sub> + d<sub>1</sub>, em ordem inversa, de modo a fechar o "
            "contorno. Na lista de vértices, esses 2k pontos novos são inseridos entre v<sub>i</sub> e v<sub>i+1</sub>, "
            "substituindo a aresta original: a figura passa a incluir a região varrida pelo lado, e o último lado criado "
            "é uma cópia transladada do original. Quando a opção <font face='Courier'>simplificar</font> está ativa "
            "(padrão), os vértices novos alinhados com os vizinhos são removidos; assim, uma trajetória reta subdividida "
            "em vários pontos produz o mesmo resultado que a trajetória com apenas os dois extremos."),
          p("<b>Exemplo.</b> O lado direito do quadrado unitário, (1,0)-(1,1), desliza pela trajetória "
            "[(0,0), (1,1), (2,-1), (3,2), (4,3), (5,1)] (Figuras 2 e 3). Em todas as etapas ΔX = +1, enquanto ΔY alterna "
            "de sinal (+1, -2, +3, +1, -2). O resultado tem 4 + 2·5 = 14 vértices, sem nenhum vértice alinhado a descartar, "
            "pois a direção do deslocamento muda em todas as etapas. Cada etapa acrescenta a área do paralelogramo "
            "varrido, |lado × Δ| = |(0,1) × (1, ΔY)| = 1: apenas a componente do deslocamento <b>perpendicular</b> ao lado "
            "(aqui, ΔX) gera área, enquanto ΔY só inclina o trecho. A área final é, portanto, 1 + 5·1 = 6, o mesmo valor "
            "calculado pela implementação. Como X cresce estritamente, posições sucessivas do lado não se sobrepõem e o "
            "contorno não se cruza. Uma trajetória que fizesse o lado voltar sobre a região já varrida, ou varrer para "
            "dentro da própria figura, criaria auto-interseção; nesse caso o sweep é rejeitado com "
            "<font face='Courier'>FiguraInvalidaError</font> e a figura permanece intacta."),
          KeepTogether([
              Image(os.path.join(EVID, "exemplo_sweep_alternativo.png"), 10.0 * cm, 10.0 * 0.7333 * cm),
              p("<b>Figura 2.</b> Trajetória do exemplo: pontos P0 a P5 (como P0 = (0,0), as coordenadas são os "
                "deslocamentos acumulados) e deslocamento (ΔX, ΔY) de cada etapa.", PC)]),
          Spacer(1, 4),
          KeepTogether([
              Image(os.path.join(EVID, "exemplo_sweep_alternativo_quadrado.png"), 17.0 * cm, 17.0 * 0.432 * cm),
              p("<b>Figura 3.</b> Quadrado antes e depois de <font face='Courier'>desliza_lado(1, trajetória)</font>. À "
                "direita, o lado deslizado aparece em cada posição P0 a P5; o polígono resultante, com 14 vértices e área "
                "6, foi calculado pela classe <font face='Courier'>Figura</font>.", PC)]),
          Spacer(1, 4),
          p("<b>Complexidade.</b> Perímetro, área e desenho: O(n). Cada edição reconstrói a lista e a revalida em "
            "O(n<super>2</super>), por causa do teste de auto-interseção, que é o custo dominante. Concatenação e "
            "sweep: O(n<super>2</super>), pela mesma razão.")]

    # ============================================================ 6. BANDEJAO
    s += [p("6. Aplicação: fila do bandejão", H1),
          p("<font face='Courier'>Bandejao</font> usa uma <font face='Courier'>Fila</font> (simples) de pedidos. Todas as "
            "operações recebem o instante <font face='Courier'>agora</font> explicitamente, o que torna a simulação "
            "determinística e testável (sem <i>sleep</i>). O prato da frente fica pronto em <i>_pronto</i>; o da posição p "
            "fica pronto em max(_pronto, agora) + p·tempo_médio."),
          tabela([
              ["Requisito do enunciado", "Solução"],
              ["Ver o tempo de espera antes de entrar", "<font face='Courier'>previsao_para_novo_usuario()</font> (não altera a fila)"],
              ["Contador regressivo (minutos restantes, hora atual, hora de retirada)", "<font face='Courier'>contador(usuario, agora)</font> -> <font face='Courier'>Contador</font>; a hora de retirada é estável e os minutos regridem"],
              ["Desistência", "<font face='Courier'>desiste()</font>: remove no meio da fila (por isso a Fila herda a remoção por chave da lista) e adianta quem vinha depois; se for a frente, o prato em preparo é reaproveitado"],
              ["Atraso/adiantamento considerável", "<font face='Courier'>entrega(agora)</font>: se |real - previsto| &gt; tolerância, recalibra o tempo médio por média móvel exponencial (alfa) e propaga o desvio aos demais"],
              ["Usuário não apareceu", "<font face='Courier'>nao_compareceu(agora)</font>: o próximo assume o lugar/prato agora e todos os demais adiantam"],
              ["Notificação ao APP", "os métodos devolvem a lista de <font face='Courier'>Atualizacao(usuario, antiga, nova)</font>, comparando com a <b>última previsão informada</b> a cada usuário"],
          ], [6.0, 11.0]),
          Spacer(1, 4),
          p("<b>Complexidade.</b> Seja F o tamanho da fila: <i>entra</i> é O(F) (verifica duplicidade e calcula o contador); "
            "<i>desiste</i>, <i>entrega</i> e <i>nao_compareceu</i> são O(F), porque recalculam as previsões para notificar; o "
            "enfileiramento em si é O(1). <b>Melhorias possíveis</b> (não implementadas): tempos de atendimento "
            "por tipo de prato, horário de pico, penalidade a quem falta repetidamente, estimativa de tempo por "
            "regressão e múltiplos guichês (várias filas ou uma fila com N atendentes).")]

    # ============================================================ 7. TESTES
    s += [p("7. Testes", H1),
          p(f"A suíte tem <b>{n_atual} testes</b> (<font face='Courier'>unittest</font>). O mesmo <i>contrato</i> de 41 testes "
            "(205 execuções) roda para as cinco classes concretas (simples, dupla, circular, fila e deque) e verifica, depois "
            "de cada operação, os invariantes de ponteiros (início/fim, encadeamento reverso, anel circular). Um teste de "
            "modelo aleatório (1500 operações, semente fixa) compara cada classe com uma <font face='Courier'>list</font> do "
            "Python. Há testes para cada exceção (underflow, overflow, out of bound, chave ausente), para casos de borda "
            "(lista vazia, único elemento, posições 0 e n) e um teste com 50 mil nós, que confirma a ausência de recursão. "
            "As aplicações têm testes próprios (lista invertida, figuras e editor, bandejão); a interface de terminal do "
            "editor é testada por sessões completas de comandos, como as digitadas por um usuário, incluindo entradas "
            "inválidas. Um conjunto de testes <b>executa o código-base fornecido pelo professor</b> e demonstra os defeitos "
            "descritos na seção 8."),
          p("Resultado: <font face='Courier'>python -m unittest discover -s tests -t .</font> -> "
            f"<b>{n_atual} testes, 0 falhas</b> (registro em <font face='Courier'>docs/evidencias/execucao_04_suite_atual.txt</font>). "
            f"A comparação com o código bruto da IA (seção 10.5) usa a suíte do momento da refatoração ({n_v1} testes).")]

    # ============================================================ 8. PROBLEMAS
    s += [p("8. Problemas e observações", H1),
          p("<b>No código-base fornecido</b>", H2),
          tabela([
              ["Material", "Observação"],
              ["Notebook da lista dupla", "A célula de código termina dentro de uma docstring aberta (SyntaxError ao compilar); há teste que documenta o defeito."],
              ["Notebook da lista simples", "(a) <i>insereNaPosicao</i> é 1-based, ignora em silêncio posição inexistente e não atualiza <i>fim</i> ao inserir logo após o último nó, o que faz o dado seguinte ser perdido; (b) <i>deletaDoInicio</i> falha com AttributeError em lista vazia e deixa <i>fim</i> apontando para o nó removido; (c) <i>consulta</i> assume <i>dado.chave</i> mesmo para inteiros; (d) vários métodos são apenas esqueleto; (e) a dúvida sobre usar \"del\" para liberar o nó: em Python basta desligar as referências, o que é feito por <i>_isola</i> (ver observação 5 abaixo)."],
          ], [4.2, 12.8]),
          p("<b>Ambiguidades do enunciado</b>", H2),
          p("Nas operações em que o enunciado admite \"lançar exceção <i>ou</i> inserir no fim / não fazer nada\", nenhuma "
            "alternativa única foi imposta: ambas estão disponíveis por meio de <font face='Courier'>se_ausente=</font>. "
            "Entre devolver cópia ou referência nas consultas, adotou-se a referência, que é mais barata e permite ao "
            "chamador copiar quando necessário."),
          p("<b>Observações de projeto e limitações</b>", H2),
          p("<b>1)</b> <font face='Courier'>x in estrutura</font> testa a <i>chave</i> (não o item), o que difere da "
            "semântica de <font face='Courier'>list</font>. <b>2)</b> Há um único cursor de <font face='Courier'>consulta_proxima</font> por "
            "estrutura; duas varreduras intercaladas interferem entre si (para varreduras independentes há "
            "<font face='Courier'>ocorrencias(k)</font>). <b>3)</b> A ordenação por bolha é O(n<super>2</super>), por exigência do "
            "enunciado (\"baseada em troca\"); em vocabulários grandes a lista invertida não deve ser ordenada. "
            "<b>4)</b> <font face='Courier'>copia()</font> é rasa. <b>5)</b> Listas duplas e circulares formam ciclos de "
            "referência (prox/ant); o coletor cíclico do Python os libera, e <font face='Courier'>limpa()</font>/<i>_isola</i> "
            "quebram os elos explicitamente; não foi medido vazamento. <b>6)</b> <font face='Courier'>concatena</font> e "
            "<font face='Courier'>insere_lista_*</font> <i>movem</i> os nós da outra lista quando ela é da mesma classe "
            "(efeito colateral intencional e documentado); <i>copiar=True</i> a preserva. <b>7)</b> A validação geométrica "
            "O(n<super>2</super>) a cada edição domina o custo do editor, que não é adequado a polígonos com milhares de "
            "vértices.")]

    # ============================================================ 9. CONCLUSÃO
    s += [p("9. Conclusão", H1),
          p("A hierarquia atende ao enunciado com uma única implementação das operações (em "
            "<font face='Courier'>EstruturaLinear</font> e <font face='Courier'>ListaEncadeada</font>) reaproveitada por cinco "
            "classes; fila e deque decorrem diretamente das listas e ainda permitem a remoção no meio exigida pelo "
            "bandejão. A diferença de custo entre as variantes foi confirmada por medição: a lista dupla elimina o "
            "<i>remove do fim</i> e o acesso ao fim em O(n) da simples, ao custo de um ponteiro por nó, e a lista circular "
            "modela naturalmente as figuras fechadas. Os três problemas foram resolvidos e cobertos por testes, incluindo "
            "a concatenação e o sweep do editor de figuras, cujo comportamento corresponde às Figuras 1 e 2 do enunciado. "
            "Os principais limites são o custo O(n<super>2</super>) de validar figuras a cada edição, a busca linear na lista "
            "invertida (mitigada por um índice opcional) e o cursor único de <font face='Courier'>consulta_proxima</font>."),
          PageBreak()]

    # ============================================================ 10. POST-MORTEM
    s1 = prompts_registrados("log_de_prompts_01.md")
    s2 = prompts_registrados("log_de_prompts_02.md")

    def s2_hora(n):
        return s2[n][0].rsplit("—", 1)[-1].strip()

    def s2_celula(n):
        texto = s2[n][1].strip()
        if len(texto) > 400:                     # prompt longo: só o título literal
            titulo = texto.splitlines()[0].lstrip("# ").strip()
            n = f"{len(texto):,}".replace(",", ".")      # separador de milhar brasileiro
            return f"<i>[texto colado, {n} caracteres]</i> \"{esc(titulo)}\""
        texto = re.sub(r"\n\s*\n+", "\n", texto)
        return "\"" + esc(texto).replace("\n", "<br/>") + "\""

    s += [p("10. Post-mortem da IA", H1),
          p("O código inicial foi gerado com apoio de um assistente de IA (Claude, da Anthropic), a partir do prompt "
            "da seção 10.1, com o enunciado e os dois notebooks do professor anexados; a revisão final (relatório, "
            "interface de terminal do editor e correções) foi feita numa segunda sessão, também listada na seção 10.1. "
            "O código bruto apresentado em "
            "<font face='Courier'>docs/evidencias/v0_codigo_bruto_ia/</font> foi <b>reconstituído</b> desfazendo, por "
            "<i>patch</i> reverso, exatamente as correções descritas nas seções 10.3 e 10.4, pois o registro original da "
            "geração não foi preservado; o diff completo entre as duas versões está em "
            "<font face='Courier'>docs/evidencias/diff_v0_para_v1.patch</font>. Como evidência de execução são citados "
            "apenas os registros existentes no repositório."),
          p("10.1 Log de iteração e prompts-chave", H2),
          p("Os prompts abaixo são transcritos <b>literalmente</b> dos registros das duas sessões de trabalho com o "
            "assistente (<font face='Courier'>docs/evidencias/log_de_prompts_01.md</font> e "
            "<font face='Courier'>log_de_prompts_02.md</font>), que também trazem o texto integral dos prompts longos e "
            "os pedidos apenas operacionais."),
          p("<b>Sessão 1 - geração do código (24/11/2026).</b> <b>Prompt 1</b> (com anexos: enunciado, "
            "ListaEncadeadaSimples_01.ipynb, ListaEncadeadaDupla_01.ipynb):"),
          codigo(literal(s1[1][1])),
          p(f"<b>Prompt 2</b> (retomada após interrupção da sessão): <i>\"{esc(s1[2][1])}\"</i>. "
            "Nesse ponto o ambiente de execução havia sido reiniciado, e o projeto foi reconstruído a partir do código "
            "já produzido, com as correções incorporadas e a suíte reexecutada. Os prompts 3 e 4 dessa sessão "
            f"(<i>\"{esc(s1[3][1])}\"</i> e o pedido de gravar o projeto no computador) e o prompt 5, de 06/12/2026, "
            "sobre continuar o trabalho no editor, foram apenas operacionais."),
          p("O desenvolvimento seguiu as fases: (1) classe abstrata e listas; (2) filas; (3) lista invertida; "
            "(4) geometria, figuras e editor; (5) bandejão; (6) testes de contrato; (7) correções guiadas pelos testes; "
            "(8) relatório. Os fragmentos brutos da seção 10.2 são os trechos que precisaram de correção."),
          p("<b>Sessão 2 - revisão e finalização (06/12/2026)</b>, com o Claude Code (extensão do VS Code, modelo "
            "<font face='Courier'>claude-opus-5-5</font>), trabalhando diretamente no repositório. Prompts curtos "
            "aparecem na íntegra; dos prompts longos, preparados à parte e colados, aparece o título literal:"),
          tabela([["Nº", "Hora", "Prompt", "Resultado"]] + [
              [str(n), s2_hora(n), s2_celula(n), resultado] for n, resultado in [
                  (1, "Auditoria inicial, sem alterações: suíte executada, pendências da entrega e divergências entre "
                      "o checklist e o código."),
                  (2, "Folha de rosto gerada a partir do modelo anexado (PDF)."),
                  (4, "Dados definitivos da folha de rosto, relatório e folha de rosto em PDFs separados, ambiente "
                      "reproduzível e revisão da documentação."),
                  (5, "Imagem da trajetória do sweep (Figura 2), gerada por "
                      "<font face='Courier'>docs/gerar_figuras.py</font>."),
                  (6, "Imagem do quadrado antes e depois do sweep (Figura 3), com o polígono calculado pela classe "
                      "<font face='Courier'>Figura</font>."),
                  (7, "Novo exemplo de sweep no relatório e explicação do conceito (seção 5)."),
                  (8, "Reestruturação acadêmica do relatório (seções 1 a 10)."),
                  (9, "Diagnóstico: editor completo como biblioteca, porém sem interface de uso; dois defeitos "
                      "encontrados (perda das figuras originais numa concatenação inválida; desenho na tela "
                      "inutilizado depois de salvar em arquivo)."),
                  (10, "Correção dos dois defeitos, interface de terminal "
                       "(<font face='Courier'>aplicacoes/terminal_figuras.py</font>) e 15 testes novos."),
              ]] + [["11-17", "", "Pedidos operacionais (versionamento, integração ao repositório do grupo e "
                     "registro dos prompts).", "Texto integral no registro."]],
              [1.0, 1.1, 8.0, 6.9]),
          Spacer(1, 4),
          p("10.2 Código bruto devolvido pela IA (antes de qualquer modificação)", H2),
          p("<b>Fragmento A</b> - <font face='Courier'>ListaEncadeada._prepara_outra</font> (decide se os nós da outra lista "
            "podem ser movidos):"),
          codigo(trecho_v0("estruturas/listas.py", "_prepara_outra")),
          p("<b>Fragmento B</b> - <font face='Courier'>Bandejao._diferencas</font> e uma chamada (determina quem deve ser avisado):"),
          codigo(trecho_v0("aplicacoes/bandejao.py", "_diferencas") + "\n\n# em Bandejao.entrega():\n"
                 "antes = self._previsoes(agora)        # recalculada com o relogio ATUAL\n"
                 "...\n"
                 "return entregue, self._diferencas(antes, agora)"),
          p("10.3 Code review do código gerado pela IA", H2),
          tabela([
              ["#", "Onde", "Falha identificada", "Como foi detectada", "Gravidade"],
              ["1", "<i>_prepara_outra</i> (A)", "Decide <i>mover</i> nós comparando o tipo de <b>nó</b> (<i>_classe_no</i>) e não a <b>classe</b> da lista. <i>Fila</i> e <i>ListaEncadeadaSimples</i> compartilham <i>NoDaLista</i>, então <i>fila.concatena(lista_simples)</i> esvaziava silenciosamente a lista passada (efeito colateral em estrutura de outro tipo). Caso latente e mais grave: <i>ListaEncadeadaDupla.concatena(ListaCircularDupla)</i> move nós de um anel para uma lista não circular, corrompendo as duas.", "Teste de contrato <i>test_concatena_com_copia_e_com_outro_tipo</i> (falhava apenas em Fila). O caso circular não era coberto; o teste <i>test_concatena_circular_em_dupla_...</i>, escrito na análise da causa, também reprova no código bruto.", "Alta (integridade da estrutura)"],
              ["2", "<i>_diferencas</i> (B)", "O \"horário antigo\" da notificação era recalculado com o relógio atual, em vez de ser a última previsão <b>informada</b> ao usuário. O aviso mostrava, por exemplo, \"12:08 -> 12:10\" quando o usuário tinha visto 12:04, ou seja, +2 min em vez dos +6 min efetivamente percebidos.", "Dois testes do bandejão (<i>test_atraso_consideravel_aumenta_previsoes</i> e <i>test_aviso_compara_com_a_ultima_previsao_informada</i>). Na demonstração, o aviso ao usuário caio saía \"12:08 -> 12:10 (+2,0)\" em vez de \"12:04 -> 12:10 (+6,0)\".", "Média (resultado incorreto ao usuário final)"],
              ["3", "<i>Bandejao</i> (custo)", "Recalcula a previsão de toda a fila (O(F)) a cada evento; correto, porém pouco escalável.", "Revisão de complexidade", "Baixa (mantido e documentado)"],
              ["4", "Testes gerados junto com o código", "Em duas rodadas iniciais, parte das falhas era erro <b>do teste</b>, não do código (contagem de palavras e posições na lista invertida; cenários tidos como inválidos que, conferidos à mão, eram figuras válidas). Os valores esperados foram corrigidos por conferência manual, sem ajustar o código para passar.", "Reexecução e conferência manual", "Informativa"],
          ], [0.6, 2.6, 6.4, 5.2, 2.2]),
          Spacer(1, 4),
          p("O código gerado <b>não</b> apresentou vazamentos de memória nem recursão profunda (percursos iterativos; teste "
            "com 50 mil nós). A \"falta de índices\" mencionada no enunciado aparece como busca linear na lista invertida: "
            "não é um erro da IA, pois é a estrutura exigida, mas a alternativa <i>usar_hash</i> foi acrescentada e medida "
            "(seção 4)."),
          p("10.4 Justificativa de refatoração", H2),
          p("<b>Falha 1.</b> Em <font face='Courier'>_prepara_outra</font>, a condição passou a ser "
            "<font face='Courier'>type(outra) is not type(self)</font>: só se movem nós entre listas de <b>exatamente a mesma "
            "classe</b>, nas quais o encadeamento é idêntico; qualquer outra estrutura é <i>copiada</i> e permanece intacta. Isso "
            "elimina tanto o esvaziamento inesperado quanto a mistura de anel circular com lista aberta, ao custo de uma cópia "
            "O(m) nesses casos mistos, que são raros. <b>Falha 2.</b> Cada <font face='Courier'>Pedido</font> passou a guardar "
            "<font face='Courier'>hora_prevista</font> (a última previsão informada); <font face='Courier'>_diferencas(agora)</font> "
            "compara com ela, devolve as mudanças e registra a nova previsão, e os três pontos de chamada (<i>desiste</i>, "
            "<i>nao_compareceu</i>, <i>entrega</i>) deixaram de precisar de um \"antes\" calculado. Alteração menor, sem custo: "
            "<font face='Courier'>troca()</font> passou a rejeitar <i>bool</i> como posição, coerente com as demais validações. "
            "O diff completo (9 trechos) está em <font face='Courier'>docs/evidencias/diff_v0_para_v1.patch</font>."),
          p("10.5 Evidência de testes", H2),
          p("A <b>mesma suíte</b> foi executada contra o código bruto (v0) e contra o código refatorado (v1):"),
          tabela([
              ["Versão", "Testes executados", "Falhas", "Registro"],
              ["v0 (bruto da IA)", str(n_v0), str(len(falhas_v0)), "execucao_01_suite_atual_contra_codigo_bruto_v0.txt"],
              ["v1 (refatorado)", str(n_v1), "0", "execucao_02_suite_final_v1.txt"],
          ], [3.4, 3.2, 2.0, 8.4]),
          Spacer(1, 4),
          p("Falhas do v0: " + "; ".join(f"<font face='Courier'>{esc(n)}</font>" for n, _ in falhas_v0) + ". "
            "O v0 executa 7 testes a menos porque o módulo <i>test_codigo_base_professor</i>, que só exercita o código do "
            "professor, não foi incluído nessa execução. Todas as falhas são corrigidas no v1. Para reproduzir: copiar "
            "<font face='Courier'>docs/evidencias/v0_codigo_bruto_ia/{estruturas,aplicacoes}</font> para um diretório vazio, "
            "junto com <font face='Courier'>tests/</font>, <font face='Courier'>legado/</font> e <font face='Courier'>dados/</font>, e "
            "executar <font face='Courier'>python -m unittest tests.test_contrato_listas tests.test_bandejao tests.test_figuras "
            "tests.test_lista_invertida</font>.")]

    return s


def gera(saida, flowables, titulo, primeira, demais):
    doc = SimpleDocTemplate(saida, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=2 * cm, title=titulo,
                            author=", ".join(n for n, _ in INTEGRANTES))
    doc.build(flowables, onFirstPage=primeira, onLaterPages=demais)
    print("gerado:", saida)


def main():
    # Cada PDF recebe flowables novos (um flowable do reportlab não deve ser reaproveitado entre documentos).
    gera(SAIDA_ROSTO, folha_de_rosto(), f"MAE014 - {AVALIACAO} - Folha de rosto",
         rodape_capa, rodape_capa)
    gera(SAIDA_RELATORIO, corpo(), f"MAE014 - {AVALIACAO} - Relatório de Análise Crítica",
         rodape_relatorio(0), rodape_relatorio(0))
    gera(SAIDA_COMPLETO, folha_de_rosto() + [PageBreak()] + corpo(),
         f"MAE014 - {AVALIACAO} - Relatório completo (folha de rosto + relatório)",
         rodape_capa, rodape_relatorio(1))


if __name__ == "__main__":
    main()
