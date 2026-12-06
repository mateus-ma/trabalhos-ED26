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
    """Flowables do relatório (seções 1 a 9), sem folha de rosto."""
    n_v1, _, _ = resumo_execucao("execucao_02_suite_final_v1.txt")
    n_v0, falhas_v0, _ = resumo_execucao("execucao_01_suite_atual_contra_codigo_bruto_v0.txt")
    s = []

    # ============================================================ 1. INTRODUÇÃO
    s += [p("1. Visão geral e organização dos módulos", H1),
          p("O trabalho implementa em Python uma hierarquia de estruturas lineares encadeadas e resolve os três "
            "problemas propostos (lista invertida, editor de figuras planas e fila do bandejão). A decisão central "
            "de projeto foi concentrar <b>toda a lógica de nós/ponteiros em um único lugar</b> e deixar as classes "
            "concretas com poucas linhas, de modo que lista simples, lista dupla, lista circular, fila e deque "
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
            "<font face='Courier'>_primeiro_no</font>, <font face='Courier'>_inicializa_armazenamento</font>) - "
            "padrão <i>Template Method</i>. <font face='Courier'>ListaEncadeada</font> implementa essas primitivas "
            "sobre um único método de religação, <font face='Courier'>_encadeia_entre(ant, primeiro, ultimo, post)</font>, "
            "que serve para inserir um nó, uma lista inteira (<font face='Courier'>insere_lista</font>) ou "
            "concatenar; a única diferença real entre lista simples e dupla é o método <font face='Courier'>_liga(a, b)</font>."),
          p("<b>Decisões de interface.</b> Posições são 0-based e, fora do intervalo, lançam "
            "<font face='Courier'>PosicaoInvalidaError</font> (também um <font face='Courier'>IndexError</font>); chaves "
            "ausentes lançam <font face='Courier'>ChaveNaoEncontradaError</font> (também um "
            "<font face='Courier'>LookupError</font>). Onde o enunciado oferece duas alternativas (\"lançar exceção "
            "<i>ou</i> inserir no fim / não fazer nada\"), a escolha é do chamador via "
            "<font face='Courier'>se_ausente=</font>. \"Consultar\" devolve referência; \"recuperar\" remove e devolve. "
            "O operador <font face='Courier'>[]</font>, <font face='Courier'>iter</font>, <font face='Courier'>reversed</font> "
            "e <font face='Courier'>in</font> (por chave) estão disponíveis. A capacidade é opcional "
            "(<font face='Courier'>capacidade=</font>), o que dá sentido a \"cheia/overflow\" em estruturas que, em "
            "Python, seriam ilimitadas. O cursor de <font face='Courier'>consulta_proxima</font> é invalidado a "
            "qualquer modificação da estrutura (contador de versão).")]

    # ============================================================ 2. ROTINAS
    s += [p("2. Descrição das rotinas e complexidades", H1),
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
            "(saída completa em <font face='Courier'>docs/evidencias/benchmark.txt</font>; os tempos dependem da "
            "máquina): acessar a posição n-2 de 8000 itens custou ~21 ms em 200 acessos na simples contra ~0,05 ms "
            "na dupla; a ordenação por bolha de 200, 400 e 800 itens levou ~2, ~8 e ~33 ms (crescimento quadrático) e "
            "apenas ~0,02-0,06 ms quando a lista já estava ordenada (melhor caso linear); enfileirar/desenfileirar "
            "20, 40 e 80 mil itens cresceu de forma linear (~13, ~27, ~54 ms).")]

    # ============================================================ 3. LISTA INVERTIDA
    s += [p("3. Aplicação: lista invertida (lista simples de listas simples)", H1),
          p("<font face='Courier'>ListaInvertida</font> mantém uma <font face='Courier'>ListaEncadeadaSimples</font> de "
            "<font face='Courier'>EntradaDoIndice</font>; cada entrada guarda a palavra e uma "
            "<font face='Courier'>ListaEncadeadaSimples</font> de <font face='Courier'>Ocorrencia(linha, posicao)</font>, "
            "ambas começando em 1. As palavras são normalizadas com <i>casefold</i> (\"Casa\" = \"casa\"), mas "
            "<b>acentos são preservados</b> (\"é\" e \"e\" são palavras distintas; escolha documentada em teste). O arquivo é "
            "lido linha a linha, sem carregá-lo inteiro na memória."),
          p("<b>Complexidade.</b> Com N palavras no texto e V palavras distintas, a indexação é O(N·V) porque cada "
            "palavra exige uma busca linear na lista de palavras (as ocorrências são acrescentadas no fim em O(1)); "
            "a consulta \"onde aparece a palavra w?\" custa O(V + k), com k ocorrências. A opção "
            "<font face='Courier'>usar_hash=True</font> acrescenta um dicionário auxiliar e reduz a indexação a O(N) "
            "esperado, sem alterar o resultado: com N = 8000 palavras, V = 2000 o tempo caiu de ~770 ms para ~8,5 ms "
            "(benchmark). A estrutura exigida pelo enunciado continua sendo a lista de listas; o dicionário é só um índice "
            "de acesso. O espaço é O(N) nós de ocorrência + O(V) entradas.")]

    # ============================================================ 4. EDITOR
    s += [p("4. Aplicação: editor de figuras planas", H1),
          p("Cada <font face='Courier'>Figura</font> guarda seus vértices em uma lista duplamente encadeada: "
            "<font face='Courier'>ListaCircularDupla</font> para figuras <b>fechadas</b> (o último vértice liga ao primeiro, "
            "sem repetir o ponto) e <font face='Courier'>ListaEncadeadaDupla</font> para <b>abertas</b>. A convenção "
            "\"último ponto igual ao primeiro\" do enunciado é reconhecida na leitura (<i>tipo auto</i>). O "
            "<font face='Courier'>EditorDeFiguras</font> gerencia a lista de figuras (também uma lista dupla, com chave = nome): "
            "criar, remover, perímetro, ordenar por perímetro, carregar/salvar .txt/.csv "
            "(<font face='Courier'>nome; tipo; x,y; x,y; ...</font>, erros indicam a linha) e desenhar (SVG sem dependências ou "
            "matplotlib)."),
          p("<b>Validação.</b> O enunciado pede garantir que o percurso \"não tenha linhas se cruzando\". Optou-se por "
            "<b>rejeitar</b> (<font face='Courier'>FiguraInvalidaError</font>) em vez de reordenar pontos, testando "
            "cruzamentos, toques, sobreposição colinear e arestas de comprimento zero em O(n<super>2</super>). Toda edição valida "
            "o resultado <i>antes</i> de aplicá-lo, então uma edição inválida deixa a figura intacta."),
          p("<b>Edições.</b> <i>Translação</i> e <i>escala</i> (fator &gt; 0, em torno do centro dos vértices afetados ou de um "
            "centro dado) aceitam um vértice, uma subsequência consecutiva (i..j) ou a figura toda; há também "
            "<font face='Courier'>altera_vertice</font>. <i>Concatenação</i> apaga a aresta (i, i+1) de uma figura e a aresta (j, j+1) "
            "da outra e liga as extremidades (inverte o sentido da segunda se as orientações diferirem): dois quadrados "
            "unitários lado a lado geram o retângulo de 8 vértices, perímetro 8 e área 3. O <i>sweep</i> é descrito a seguir."),
          Table([[Image(os.path.join(FIGS, "concat_antes.png"), 5.6 * cm, 4.2 * cm),
                  Image(os.path.join(FIGS, "concat_depois.png"), 5.6 * cm, 4.2 * cm)]],
                colWidths=[6.0 * cm] * 2),
          p("Concatenação (antes/depois), gerada por <font face='Courier'>docs/gerar_figuras.py</font>.", PC),
          Spacer(1, 4),
          p("<b>Sweep (deslizamento de um lado): conceito.</b> A aresta (i, i+1) funciona como uma régua rígida arrastada "
            "pelo plano <b>sem girar</b>, seguindo uma trajetória [t0, t1, ..., tk]. No passo m a régua está transladada pelo "
            "deslocamento <b>acumulado</b> d<sub>m</sub> = t<sub>m</sub> - t0; como só há translação, ela mantém comprimento e "
            "direção em todas as posições. A figura passa a incluir a região que a régua varre: a extremidade "
            "p<sub>a</sub> = v<sub>i</sub> percorre o caminho p<sub>a</sub> + d<sub>1</sub>, ..., p<sub>a</sub> + d<sub>k</sub> "
            "(\"ida\") e a extremidade p<sub>b</sub> = v<sub>i+1</sub> percorre o mesmo caminho deslocado, inserido em ordem "
            "inversa (\"volta\") para fechar o contorno. Na lista circular dupla isso significa trocar a aresta original por "
            "2k vértices novos entre v<sub>i</sub> e v<sub>i+1</sub>: a figura \"estica\" acompanhando a trajetória, e o lado "
            "final é uma cópia transladada do original. Vértices novos colineares com os vizinhos (por exemplo, uma trajetória "
            "reta subdividida em vários pontos) são descartados pela opção <font face='Courier'>simplificar</font>."),
          p("<b>Exemplo.</b> O lado direito do quadrado unitário, (1,0)-(1,1), desliza pela trajetória "
            "[(0,0), (1,1), (2,-1), (3,2), (4,3), (5,1)]. Em toda etapa ΔX = +1, enquanto ΔY muda de sinal (+1, -2, +3, +1, -2). "
            "O resultado tem 4 + 2·5 = 14 vértices (nenhum colinear a descartar, pois a direção muda a cada etapa). Cada etapa "
            "acrescenta a área do paralelogramo varrido, |lado × Δ| = |(0,1) × (1, ΔY)| = 1: só a componente do deslocamento "
            "<b>perpendicular</b> ao lado (aqui ΔX) gera área; ΔY apenas inclina o trecho. Por isso a área final é "
            "1 + 5·1 = 6, o mesmo valor calculado pela implementação. Como X cresce estritamente, posições sucessivas do lado "
            "nunca se sobrepõem e o contorno não se cruza. Uma trajetória que fizesse o lado voltar sobre a região já varrida, "
            "ou varrer para dentro da própria figura, criaria auto-interseção: o sweep é rejeitado com "
            "<font face='Courier'>FiguraInvalidaError</font> e a figura fica intacta."),
          KeepTogether([
              Image(os.path.join(EVID, "exemplo_sweep_alternativo.png"), 10.0 * cm, 10.0 * 0.7333 * cm),
              p("Trajetória do exemplo: pontos P0 a P5 (coordenadas = deslocamento acumulado, pois P0 = (0,0)) e "
                "deslocamento (ΔX, ΔY) de cada etapa.", PC)]),
          Spacer(1, 4),
          KeepTogether([
              Image(os.path.join(EVID, "exemplo_sweep_alternativo_quadrado.png"), 17.0 * cm, 17.0 * 0.432 * cm),
              p("Quadrado antes e depois de <font face='Courier'>desliza_lado(1, trajetória)</font>: o lado direito aparece "
                "em cada posição P0 a P5; o polígono resultante foi calculado pela própria classe "
                "<font face='Courier'>Figura</font>. Imagens geradas por <font face='Courier'>docs/gerar_figuras.py</font>. "
                "Exemplo complementar: a Figura 2 do enunciado não estava disponível, e a interpretação do sweep continua "
                "pendente de validação pelo grupo (§6).", PC)]),
          Spacer(1, 4),
          p("<b>Complexidade.</b> Perímetro, área e desenho: O(n). Cada edição reconstrói a lista e revalida: "
            "O(n<super>2</super>) por causa do teste de auto-interseção (custo dominante; ver melhorias). Concatenação e "
            "sweep: O(n<super>2</super>) pela mesma razão.")]

    # ============================================================ 5. BANDEJAO
    s += [p("5. Aplicação: fila do bandejão", H1),
          p("<font face='Courier'>Bandejao</font> usa uma <font face='Courier'>Fila</font> (simples) de pedidos. Todas as operações recebem "
            "o instante <font face='Courier'>agora</font> explicitamente, o que torna a simulação determinística e testável "
            "(sem <i>sleep</i>). O prato da frente fica pronto em <i>_pronto</i>; o da posição p fica pronto em "
            "max(_pronto, agora) + p·tempo_médio."),
          tabela([
              ["Requisito do enunciado", "Como foi resolvido"],
              ["Ver o tempo de espera antes de entrar", "<font face='Courier'>previsao_para_novo_usuario()</font> (não altera a fila)"],
              ["Contador regressivo (minutos restantes, hora atual, hora de retirada)", "<font face='Courier'>contador(usuario, agora)</font> -> <font face='Courier'>Contador</font>; a hora de retirada é estável e os minutos regridem"],
              ["Desistência", "<font face='Courier'>desiste()</font>: remove no meio da fila (por isso a Fila herda a remoção por chave da lista) e adianta quem vinha depois; se for a frente, o prato em preparo é reaproveitado"],
              ["Atraso/adiantamento considerável", "<font face='Courier'>entrega(agora)</font>: se |real - previsto| &gt; tolerância, recalibra o tempo médio por média móvel exponencial (alfa) e propaga o desvio aos demais"],
              ["Usuário não apareceu", "<font face='Courier'>nao_compareceu(agora)</font>: o próximo assume o lugar/prato agora e todos os demais adiantam"],
              ["Notificação ao APP", "os métodos devolvem a lista de <font face='Courier'>Atualizacao(usuario, antiga, nova)</font>, comparando com a <b>última previsão informada</b> a cada usuário"],
          ], [6.0, 11.0]),
          Spacer(1, 4),
          p("<b>Complexidade.</b> Seja F o tamanho da fila: <i>entra</i> O(F) (checa duplicidade e calcula o contador), "
            "<i>desiste</i> O(F), <i>entrega</i> e <i>nao_compareceu</i> O(F) por recalcular as previsões para notificar; o "
            "enfileiramento em si é O(1). <b>Melhorias possíveis</b> (já discutidas, não implementadas): tempos de atendimento "
            "por tipo de prato, horário de pico, penalidade a quem falta repetidamente, estimativa de tempo por "
            "regressão e múltiplos guichês (várias filas ou uma fila com N atendentes).")]

    # ============================================================ 6. PROBLEMAS
    s += [p("6. Problemas, inconsistências e observações", H1),
          p("<b>No enunciado e no material fornecido</b>", H2),
          tabela([
              ["Ponto", "Observação / decisão"],
              ["Figuras 1 e 2 do enunciado", "O arquivo \"PDF\" recebido continha apenas o texto (as imagens não estavam disponíveis). A concatenação é descrita com exemplo (dois quadrados -> retângulo de 8 vértices) e foi reproduzida; o <b>sweep foi interpretado</b> a partir do texto (\"deslocar o lado criando os vértices necessários para acompanhar a trajetória\"). <b>Pendente:</b> a interpretação ainda será validada pelo grupo com as figuras originais."],
              ["Notebook da lista dupla", "A célula de código termina dentro de uma docstring aberta (SyntaxError ao compilar). Há teste que documenta isso."],
              ["Notebook da lista simples", "(a) <i>insereNaPosicao</i> é 1-based, ignora em silêncio posição inexistente e não atualiza <i>fim</i> ao inserir logo após o último nó, o que faz o dado seguinte ser perdido; (b) <i>deletaDoInicio</i> falha com AttributeError em lista vazia e deixa <i>fim</i> pendente; (c) <i>consulta</i> assume <i>dado.chave</i> mesmo para inteiros; (d) vários métodos são só esqueleto; (e) a dúvida sobre \"del\" para liberar o nó é respondida em §7: em Python basta desligar as referências (feito por <i>_isola</i>)."],
              ["Ambiguidades \"exceção ou ...\"", "Resolvidas com <i>se_ausente=</i> (nenhuma escolha única é imposta)."],
              ["Cópia x referência em consultas", "Escolhida a referência (mais barata; o chamador pode copiar)."],
              ["Prazo de entrega", "O enunciado não informa o prazo (consta apenas que as avaliações em sala ocorrem de 17/11 a 08/12/2026). Prazo confirmado pelo grupo: 06/12/2026, 23h59."],
              ["Nome da disciplina", "O enunciado diz \"Tópicos em Ciência de Dados B\"; os notebooks dizem \"Estrutura de Dados\" (mesmo código MAE014). Na folha de rosto foi usado o nome definido pelo grupo: \"Top. Ciência de Dados: Estrutura de Dados\"."],
              ["\"GitHub Classroom / GitLab CI\"", "Foi incluído um workflow do GitHub Actions (.github/workflows/testes.yml): instala requirements-dev.txt, roda a suíte em Python 3.10 a 3.14 (Ubuntu) e 3.12 (Windows), falha se algum teste for pulado e gera os PDFs. <b>Ainda não foi executado no GitHub</b> no momento desta versão do relatório."],
          ], [4.2, 12.8]),
          p("<b>Observações de projeto (não são defeitos corrigidos)</b>", H2),
          p("<b>1)</b> <font face='Courier'>x in estrutura</font> testa a <i>chave</i> (não o item), o que surpreende quem espera a "
            "semântica de <font face='Courier'>list</font>. <b>2)</b> Há um único cursor de <font face='Courier'>consulta_proxima</font> por "
            "estrutura; duas varreduras intercaladas se atrapalham (para varreduras independentes use "
            "<font face='Courier'>ocorrencias(k)</font>). <b>3)</b> A ordenação por bolha é O(n<super>2</super>) por exigência do enunciado "
            "(\"baseada em troca\"); em vocabulários grandes a lista invertida não deve ordenar. <b>4)</b> <font face='Courier'>copia()</font> "
            "é rasa. <b>5)</b> Listas duplas/circulares formam ciclos de referência (prox/ant); o coletor cíclico do Python os libera, "
            "e <font face='Courier'>limpa()</font>/<i>_isola</i> quebram os elos explicitamente - não foi medido vazamento. "
            "<b>6)</b> <font face='Courier'>concatena</font> e <font face='Courier'>insere_lista_*</font> <i>movem</i> os nós de "
            "outra lista (efeito colateral intencional, documentado) - use <i>copiar=True</i> para preservá-la. "
            "<b>7)</b> A validação geométrica O(n<super>2</super>) a cada edição domina o custo do editor; o código não é "
            "adequado a polígonos com milhares de vértices.")]

    # ============================================================ 7. TESTES
    s += [p("7. Testes", H1),
          p(f"A suíte tem <b>{n_v1} testes</b> (<font face='Courier'>unittest</font>). Só um deles depende de biblioteca externa: "
            "<i>test_desenha_com_matplotlib</i> exige o matplotlib e é <b>pulado</b> se ele não estiver instalado; com "
            "<font face='Courier'>requirements-dev.txt</font> instalado nenhum teste é pulado. O mesmo "
            "<i>contrato</i> de 41 testes (205 execuções) roda para as cinco classes concretas (simples, dupla, circular, fila, deque) e "
            "verifica, depois de cada operação, invariantes de ponteiros (início/fim, encadeamento reverso, anel circular). Um "
            "teste de modelo aleatório (1500 operações, semente fixa) compara cada classe com uma <font face='Courier'>list</font> do "
            "Python. Há testes por exceção (underflow, overflow, out of bound, chave ausente), por casos de borda "
            "(lista vazia, único elemento, posição 0 e n) e um teste com 50 mil nós (sem recursão). Também há testes que "
            "<b>executam o código original do professor</b> e demonstram seus defeitos (§6)."),
          p("Resultado: <font face='Courier'>python -m unittest discover -s tests -t .</font> -> "
            f"<b>{n_v1} testes, 0 falhas</b> (log completo em <font face='Courier'>docs/evidencias/execucao_02_suite_final_v1.txt</font>). "
            "A suíte completa (com matplotlib e reportlab, 0 testes pulados) foi executada com sucesso em CPython 3.10, 3.11, "
            "3.12, 3.13 e 3.14 no Windows 11 (log em <font face='Courier'>docs/evidencias/execucao_03_versoes_python.txt</font>). "
            "Versão-base recomendada: Python 3.12 (<font face='Courier'>.python-version</font>).")]

    # ============================================================ 8. CONCLUSÃO
    s += [p("8. Conclusão", H1),
          p("A hierarquia atende ao enunciado com uma única implementação das operações (em "
            "<font face='Courier'>EstruturaLinear</font>/<font face='Courier'>ListaEncadeada</font>) reaproveitada por cinco "
            "classes; fila e deque saem quase de graça das listas e ainda permitem a remoção no meio exigida pelo "
            "bandejão. A diferença de custo entre as variantes ficou mensurável: a lista dupla elimina o "
            "<i>remove do fim</i> e o acesso ao fim em O(n) da simples, ao custo de um ponteiro por nó; a lista circular "
            "modela naturalmente figuras fechadas. Os três problemas foram resolvidos e cobertos por testes. "
            "Os principais limites são o custo O(n<super>2</super>) de validar figuras a cada edição, a busca linear na lista "
            "invertida (mitigada por um índice opcional) e o cursor único de <font face='Courier'>consulta_proxima</font>. O "
            "ponto mais frágil do enunciado foi a ausência das figuras 1 e 2, o que obrigou a interpretar o sweep."),
          PageBreak()]

    # ============================================================ 9. POST-MORTEM
    s += [p("9. Post-mortem da IA", H1),
          p("<b>Ressalva de transparência.</b> O código inicial foi gerado com apoio de um assistente de IA "
            "(Claude, da Anthropic) a partir do prompt abaixo, anexando o enunciado e os dois notebooks do professor. "
            "O snapshot \"bruto\" em <font face='Courier'>docs/evidencias/v0_codigo_bruto_ia/</font> foi "
            "<b>reconstituído</b> ao final do desenvolvimento desfazendo, por <i>patch</i> reverso, exatamente as correções listadas "
            "em §9.3-9.4 (o snapshot original, feito logo após a geração, foi perdido num reinício do ambiente de "
            "execução). O diff completo está em <font face='Courier'>docs/evidencias/diff_v0_para_v1.patch</font>. Os logs de "
            "execuções intermediárias daquela fase também foram perdidos; por isso a §9.3 os descreve em texto e só cita como "
            "evidência de execução os logs que existem no repositório. <b>O grupo deve revisar este texto, acrescentar os prompts "
            "que de fato usou e assumir a autoria das decisões de projeto</b> (exigência do enunciado)."),
          p("<b>Rastreabilidade no Git.</b> O desenvolvimento descrito aqui ocorreu fora de controle de versão; o repositório "
            "começa com um único commit (<font face='Courier'>ad57d70</font>) contendo o projeto já refatorado (60 arquivos). Esse "
            "histórico não foi reescrito; as alterações posteriores (folha de rosto, PDFs separados, dependências, CI e "
            "documentação) são registradas em commits incrementais a partir deste ponto. A evolução v0 -> v1 é documentada pelo "
            "snapshot e pelo diff em <font face='Courier'>docs/evidencias/</font>, não pelo histórico do Git."),
          p("9.1 Log de iteração e prompts-chave", H2),
          p("<b>Prompt 1</b> (com anexos: enunciado, ListaEncadeadaSimples_01.ipynb, ListaEncadeadaDupla_01.ipynb):"),
          codigo("\"No contexto adicionei o .pdf contendo a tarefa detalhada e dois arquivos .ipynb\n"
                 " contendo uma base de estrutura proposta pelo professor pra representar a Lista\n"
                 " Encadeada Simples e a Lista Encadeada Dupla. Elas servirao de base pra hierarquia\n"
                 " desejada na Tarefa. Quero um repositorio contendo as estruturas requisitadas e os\n"
                 " testes a serem executados. Fique atento ao 'Resultado a ser Entregue', certifique\n"
                 " que todos os pontos foram atendidos. E ao final de tudo um resumo de tudo que foi\n"
                 " feito apontando dificuldades, inconsistencias e possiveis melhorias.\""),
          p("<b>Prompt 2</b> (retomada após interrupção da sessão): <i>\"você pode continuar de onde parou?\"</i>. "
            "Nesse ponto o ambiente de execução havia sido reiniciado e o repositório foi reconstruído a partir do código "
            "já produzido, com as correções incorporadas e a suíte reexecutada."),
          p("<b>A complementar pelo grupo:</b> estes são os únicos prompts cujo texto está disponível. Os prompts das demais "
            "interações (incluindo a fase de finalização: auditoria, folha de rosto, separação dos PDFs, dependências e CI) "
            "e os de cada integrante devem ser acrescentados aqui pelo grupo, com o texto efetivamente usado. Nenhum prompt "
            "foi reconstruído ou inventado para esta seção."),
          p("Desenvolvimento em fases: (1) classe abstrata e listas; (2) filas; (3) lista invertida; (4) geometria/figuras/editor; "
            "(5) bandejão; (6) testes de contrato; (7) correções guiadas pelos testes; (8) relatório. Os fragmentos brutos abaixo "
            "são os trechos que depois precisaram de correção."),
          p("9.2 Código bruto devolvido pela IA (antes de qualquer modificação)", H2),
          p("<b>Fragmento A</b> - <font face='Courier'>ListaEncadeada._prepara_outra</font> (decide se os nós da outra lista "
            "podem ser movidos):"),
          codigo(trecho_v0("estruturas/listas.py", "_prepara_outra")),
          p("<b>Fragmento B</b> - <font face='Courier'>Bandejao._diferencas</font> e uma chamada (determina quem deve ser avisado):"),
          codigo(trecho_v0("aplicacoes/bandejao.py", "_diferencas") + "\n\n# em Bandejao.entrega():\n"
                 "antes = self._previsoes(agora)        # recalculada com o relogio ATUAL\n"
                 "...\n"
                 "return entregue, self._diferencas(antes, agora)"),
          p("9.3 Code review do código gerado pela IA", H2),
          tabela([
              ["#", "Onde", "Falha identificada", "Como foi detectada", "Gravidade"],
              ["1", "<i>_prepara_outra</i> (A)", "Decide <i>mover</i> nós comparando o tipo de <b>nó</b> (<i>_classe_no</i>) e não a <b>classe</b> da lista. <i>Fila</i> e <i>ListaEncadeadaSimples</i> compartilham <i>NoDaLista</i>, então <i>fila.concatena(lista_simples)</i> esvaziava silenciosamente a lista passada (efeito colateral em estrutura de outro tipo). Latente e pior: <i>ListaEncadeadaDupla.concatena(ListaCircularDupla)</i> move nós de um anel para uma lista não circular, corrompendo as duas.", "Teste de contrato <i>test_concatena_com_copia_e_com_outro_tipo</i> (só falhava em Fila). O caso circular não era coberto: foi escrito <i>test_concatena_circular_em_dupla_...</i> ao analisar a causa e também reprova no v0.", "Alta (integridade da estrutura)"],
              ["2", "<i>_diferencas</i> (B)", "O \"horário antigo\" da notificação era recomputado com o relógio atual em vez de ser a última previsão <b>informada</b> ao usuário. O aviso mostrava, por exemplo, \"12:08 -> 12:10\" quando o usuário tinha visto 12:04: mostrava +2 min em vez dos +6 min realmente sentidos.", "Dois testes de bandejão (<i>test_atraso_consideravel_aumenta_previsoes</i> e <i>test_aviso_compara_com_a_ultima_previsao_informada</i>). Na demonstração, o aviso a caio saía \"12:08 -> 12:10 (+2,0)\" em vez de \"12:04 -> 12:10 (+6,0)\".", "Média (resultado incorreto ao usuário final)"],
              ["3", "<i>Bandejao</i> (custo)", "Recalcula a previsão de toda a fila (O(F)) a cada evento; correto, porém não escalável.", "Revisão de complexidade", "Baixa - mantido e documentado"],
              ["4", "Testes escritos junto com o código", "Em duas rodadas iniciais houve falhas que eram erros <b>do teste</b> (contagem de palavras/posições na lista invertida, e cenários que eu julgava inválidos mas, conferidos à mão, eram figuras válidas), não do código. Foram corrigidas conferindo o valor esperado à mão, não ajustando o código para passar.", "Reexecução e conferência manual", "Informativa"],
          ], [0.6, 2.6, 6.4, 5.2, 2.2]),
          Spacer(1, 4),
          p("O código gerado <b>não</b> apresentou vazamentos nem recursão profunda (percursos iterativos; teste com 50 mil nós). "
            "A ausência de \"índices\" apontada no enunciado aparece como busca linear na lista invertida: não é um erro "
            "da IA (é a estrutura exigida), mas foi oferecida a alternativa <i>usar_hash</i> com medição."),
          p("9.4 Justificativa de refatoração", H2),
          p("<b>Falha 1.</b> Em <font face='Courier'>_prepara_outra</font>, a condição passou a ser "
            "<font face='Courier'>type(outra) is not type(self)</font>: só se movem nós entre listas de <b>exatamente a mesma "
            "classe</b> (onde o encadeamento é idêntico); qualquer outra estrutura é <i>copiada</i> e permanece intacta. Isso "
            "elimina tanto o esvaziamento surpresa quanto a mistura de anel circular com lista aberta. O custo é cópia O(m) nesses "
            "casos mistos, aceitável por ser o caso raro. <b>Falha 2.</b> Cada <font face='Courier'>Pedido</font> passou a guardar "
            "<font face='Courier'>hora_prevista</font> (a última previsão informada); <font face='Courier'>_diferencas(agora)</font> "
            "compara com ela, devolve as mudanças e registra a nova previsão, e os três pontos de chamada (<i>desiste</i>, <i>nao_compareceu</i>, <i>entrega</i>) deixaram de precisar de "
            "um \"antes\" calculado. Menor também (e sem custo): <font face='Courier'>troca()</font> passou a rejeitar "
            "<i>bool</i> como posição, coerente com as demais validações. O diff completo (9 trechos) está em "
            "<font face='Courier'>docs/evidencias/diff_v0_para_v1.patch</font>."),
          p("9.5 Evidência de testes", H2),
          p(f"A <b>mesma suíte atual</b> foi executada contra o código bruto (v0) e contra o código refatorado (v1):"),
          tabela([
              ["Versão", "Testes executados", "Falhas", "Log"],
              ["v0 (bruto da IA)", str(n_v0), str(len(falhas_v0)), "execucao_01_suite_atual_contra_codigo_bruto_v0.txt"],
              ["v1 (refatorado)", str(n_v1), "0", "execucao_02_suite_final_v1.txt"],
          ], [3.4, 3.2, 2.0, 8.4]),
          Spacer(1, 4),
          p("Falhas do v0: " + "; ".join(f"<font face='Courier'>{esc(n)}</font>" for n, _ in falhas_v0) + ". "
            "(O v0 roda 7 testes a menos porque o módulo <i>test_codigo_base_professor</i>, que só exercita o código do "
            "professor, não foi incluído na execução isolada.) Todas passam no v1. Comando de reprodução: copiar "
            "<font face='Courier'>docs/evidencias/v0_codigo_bruto_ia/{estruturas,aplicacoes}</font> para um diretório vazio "
            "junto de <font face='Courier'>tests/</font>, <font face='Courier'>legado/</font> e <font face='Courier'>dados/</font> e rodar "
            "<font face='Courier'>python -m unittest tests.test_contrato_listas tests.test_bandejao tests.test_figuras "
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
