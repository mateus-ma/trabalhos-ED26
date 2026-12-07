"""Gera os três PDFs da entrega a partir do mesmo conteúdo:

  docs/folha_rosto.pdf         só a folha de rosto (cada integrante posta a sua no AVA)
  docs/relatorio.pdf           só o relatório (análise crítica + post-mortem de IA), sem folha de rosto
  docs/relatorio_completo.pdf  folha de rosto seguida do relatório (conferência / entrega conjunta)

Todos os números do relatório são lidos dos arquivos de docs/evidencias (gerados por
``python -m experimentos`` e pela suíte de testes); nenhum é digitado aqui.

Uso (na raiz do repositório, com requirements-dev.txt instalado):  python -m docs.gerar_relatorio
Normalmente é chamado pelo roteiro da entrega:  python -m entrega continuar
"""
import ast
import json
import csv
import glob
import os
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.fonts import addMapping
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, Preformatted,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

# ------------------------------------------------- DADOS DA FOLHA DE ROSTO
UNIVERSIDADE = "Universidade Federal do Rio de Janeiro"
DISCIPLINA = "Top. Ciência de Dados: Estrutura de Dados"
SEMESTRE = "2026.2"
PROFESSOR = "Milton R. Ramirez"
AVALIACAO = "Tarefa 07"
TITULO = "Tabela de Hashing"                # como no enunciado ("Tarefa 07 - Tabela de Hashing")
CIDADE = "Rio de Janeiro"
ANO = "2026"
INTEGRANTES = [            # (nome completo, DRE)  - os mesmos da Tarefa 05
    ("Gabriel de Souza Machado González", "120066108"),
    ("Mateus Fernandes Santos", "123224894"),
    ("Ramon Silva Ramirez", "111205591"),
    ("Zico Costa", "124011595"),
]
LINK_REPOSITORIO = "https://github.com/mateus-ma/trabalhos-ED26"
# -----------------------------------------------------------------------------

def _le(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(RAIZ, "docs", "evidencias")
V0 = os.path.join(EVID, "v0_codigo_bruto_ia")
FIGS = os.path.join(RAIZ, "docs", "figuras")
SAIDA_ROSTO = os.path.join(RAIZ, "docs", "folha_rosto.pdf")
SAIDA_RELATORIO = os.path.join(RAIZ, "docs", "relatorio.pdf")
SAIDA_COMPLETO = os.path.join(RAIZ, "docs", "relatorio_completo.pdf")
LOG_V0 = "execucao_01_testes_contra_v0.txt"
LOG_FINAL = "execucao_02_suite_final.txt"



def _registra_fontes():
    """DejaVu (vem com o matplotlib): as fontes base do PDF não têm α, √, ⌊⌋, − etc."""
    try:
        import matplotlib
        pasta = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
        for nome, arquivo in [("DejaVu", "DejaVuSans.ttf"), ("DejaVu-B", "DejaVuSans-Bold.ttf"),
                              ("DejaVu-I", "DejaVuSans-Oblique.ttf"), ("DejaVu-BI", "DejaVuSans-BoldOblique.ttf"),
                              ("DejaVuMono", "DejaVuSansMono.ttf")]:
            pdfmetrics.registerFont(TTFont(nome, os.path.join(pasta, arquivo)))
        for b, i, nome in [(0, 0, "DejaVu"), (1, 0, "DejaVu-B"), (0, 1, "DejaVu-I"), (1, 1, "DejaVu-BI")]:
            addMapping("DejaVu", b, i, nome)
        return "DejaVu", "DejaVu-B", "DejaVuMono"
    except Exception as e:                       # sem matplotlib: símbolos podem sair em branco
        print("aviso: fontes DejaVu indisponíveis:", e)
        return "Helvetica", "Helvetica-Bold", "Courier"


SANS, SANS_B, MONO = _registra_fontes()
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontName=SANS_B, fontSize=15, spaceBefore=14, spaceAfter=6,
                    keepWithNext=1)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontName=SANS_B, fontSize=12, spaceBefore=10, spaceAfter=4,
                    keepWithNext=1)
P = ParagraphStyle("P", parent=ss["BodyText"], fontName=SANS, fontSize=9.2, leading=12.8, spaceAfter=5)
PC = ParagraphStyle("PC", parent=P, alignment=TA_CENTER, fontSize=8.6)
CEL = ParagraphStyle("CEL", parent=P, fontSize=8.2, leading=10.2, spaceAfter=0)
CODE = ParagraphStyle("CODE", fontName=MONO, fontSize=7.4, leading=9.2,
                      backColor=colors.HexColor("#f3f3f3"), borderPadding=4, spaceAfter=8)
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


# ------------------------------------------------------------------ utilidades
def p(texto, estilo=P):
    return Paragraph(texto, estilo)


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def cod(s):
    return f"<font face='{MONO}'>{esc(s)}</font>"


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


def figura(nome, largura_cm, legenda):
    caminho = os.path.join(FIGS, nome)
    img = Image(caminho)
    escala = largura_cm * cm / img.imageWidth
    img.drawWidth, img.drawHeight = img.imageWidth * escala, img.imageHeight * escala
    return KeepTogether([img, p(legenda, PC)])


def le_csv(nome):
    with open(os.path.join(EVID, nome), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def num(x, casas=2):
    """Número no formato brasileiro (vírgula decimal, ponto de milhar)."""
    v = float(x)
    s = f"{v:,.{casas}f}" if casas else f"{round(v):,}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def trecho_v0(arquivo, funcao):
    """Texto bruto de uma função do snapshot v0 (código antes de qualquer correção)."""
    fonte = _le(os.path.join(V0, arquivo)).replace("\r\n", "\n")
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == funcao:
            linhas = fonte.splitlines()[no.lineno - 1:no.end_lineno]
            recuo = len(linhas[0]) - len(linhas[0].lstrip())
            return "\n".join(l[recuo:] for l in linhas)
    raise KeyError(funcao)


def resumo_execucao(nome):
    txt = _le(os.path.join(EVID, nome))
    ran = int(re.search(r"Ran (\d+) tests?", txt).group(1))
    falhas = re.findall(r"^(?:FAIL|ERROR): (\w+) \(([\w.]+?)(?:\.\w+)?\)", txt, re.M)
    return ran, falhas


def contagem_testes_por_arquivo(nome):
    txt = _le(os.path.join(EVID, nome))
    cont = {}
    for m in re.finditer(r"^\w+ \((tests\.\w+)\.", txt, re.M):
        cont[m.group(1)] = cont.get(m.group(1), 0) + 1
    return cont


def prompts_registrados():
    """Entradas de todos os log_de_prompts_NN.md: [(título, texto literal)]."""
    entradas = []
    for arquivo in sorted(glob.glob(os.path.join(EVID, "log_de_prompts_[0-9][0-9].md"))):
        titulo, cerca, linhas = None, None, []
        for linha in _le(arquivo).splitlines():
            if cerca:
                if linha.strip() == cerca:
                    entradas.append((titulo, "\n".join(linhas)))
                    cerca = None
                else:
                    linhas.append(linha)
            elif linha.startswith("~~~~") or linha.startswith("```"):
                cerca = re.match(r"(~{4,}|`{3,})", linha).group(1)
                linhas = []
            elif linha.startswith("## "):
                titulo = linha[3:].strip()
    return entradas


def literal(texto, largura=100):
    """Texto literal para bloco de código, quebrado na largura da página (sem alterar o texto)."""
    return "\n".join(textwrap.fill(l, largura) if l else "" for l in texto.splitlines())


def rodape_relatorio(paginas_antes):
    def desenha(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(2 * cm, 1.2 * cm, f"MAE014 - {AVALIACAO} - Relatório de Análise Crítica")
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


NOMES_METODO = {"linear": "linear", "quadratica": "quadrática", "duplo": "duplo hash",
                "exterior": "enc. exterior", "interior": "enc. interior", "baldes": "baldes (4)"}
NOMES_FUNCAO = {"divisao": "divisão", "multiplicacao": "multiplicação", "dobra": "dobra",
                "meio_quadrado": "meio-quadrado", "extracao": "extração", "raiz": "raiz",
                "universal": "universal"}


# ------------------------------------------------------------------ corpo
def corpo():
    e1, e2, e3 = le_csv("e1_funcoes_x_metodos.csv"), le_csv("e2_custo_x_carga.csv"), le_csv("e3_degradacao.csv")
    e3ev, e4, e5 = le_csv("e3_eventos.csv"), le_csv("e4_dedup_hash_x_ordenacao.csv"), le_csv("e5_dedup_dataset.csv")
    n_final, falhas_final = resumo_execucao(LOG_FINAL)
    assert not falhas_final, "a execução registrada da suíte final tem falhas"
    n_v0, falhas_v0 = resumo_execucao(LOG_V0)
    por_arquivo = contagem_testes_por_arquivo(LOG_FINAL)
    s = []

    # ============================================================ 1. INTRODUÇÃO
    s += [p("1. Introdução", H1),
          p("A tarefa pede uma classe de tabela de hashing apoiada numa estrutura linear indexável, com chave de "
            "busca escolhida pelo grupo, função de hash intercambiável (sete tipos), os quatro tratamentos de "
            "colisão vistos em aula (endereçamento aberto, encadeamento exterior, encadeamento interior e baldes) "
            "e as operações de inserção, busca e remoção pela chave. A aplicação é a eliminação de registros "
            "duplicados de um arquivo CSV em O(n), comparada com a solução por ordenação, O(n log n)."),
          p("Duas questões que o enunciado deixa em aberto foram decididas assim: (i) <b>a duplicata é tratada como "
            "um caso de colisão</b> — a rotina de colisão já compara a chave nova com as chaves guardadas nas "
            "posições examinadas; quando encontra uma igual, aplica a política de chave repetida (erro, substitui "
            "ou ignora) em vez de procurar outra posição; (ii) <b>a comparação de desempenho serve também para "
            "decidir quando trocar a função de hash</b>: com colisões demais, a busca degrada para O(n), como numa "
            "lista encadeada; a tabela mede o custo médio das últimas inserções e, se ele passa de um limite com "
            "o fator de carga ainda baixo, sorteia outra função da família universal e reorganiza os dados."),
          p("A chave de busca das tabelas nos experimentos é o <b>DRE</b>. Na deduplicação, a chave padrão é o "
            "registro inteiro normalizado (espaços extras e maiúsculas/minúsculas ignorados); a opção "
            f"{cod('--colunas dre')} usa só o DRE. Implementação em Python 3, só com a biblioteca padrão no núcleo "
            "(matplotlib e reportlab apenas para figuras e para este relatório).")]

    # ============================================================ 2. ORGANIZAÇÃO
    s += [p("2. Organização do código", H1),
          tabela([["Módulo", "Conteúdo"],
                  [cod("hashing/chaves.py"), "Conversão determinística chave → inteiro (int, str, tupla). O "
                   + cod("hash()") + " do Python não é usado: para texto ele muda a cada execução (PYTHONHASHSEED)."],
                  [cod("hashing/funcoes.py"), "As sete funções de hash, como objetos chamáveis " + cod("f(k, m)")
                   + "; " + cod("por_nome") + ", " + cod("proximo_primo") + "."],
                  [cod("hashing/base.py"), "Classe abstrata " + cod("TabelaHash") + ": API pública (insere, busca, "
                   "remove, in, [], del, iteração), estatísticas, política de chave repetida, redimensionamento e "
                   "troca de função (" + cod("PoliticaRehash") + ", " + cod("Evento") + ")."],
                  [cod("hashing/enderecamento_aberto.py"), "Sondagem linear, quadrática e duplo hash; remoção por lápide."],
                  [cod("hashing/encadeamento.py"), "Encadeamento exterior (listas de nós) e interior (coalescido, com porão)."],
                  [cod("hashing/baldes.py"), "Baldes de tamanho fixo com transbordamento linear entre baldes."],
                  [cod("aplicacoes/deduplicacao.py"), "Deduplicador de CSV (biblioteca e linha de comando) e a "
                   "solução por ordenação (merge sort) para comparação."],
                  [cod("dados/gerar_dataset.py"), "Gerador do dataset sintético de alunos e do gabarito de duplicatas."],
                  [cod("experimentos/"), "E1 a E5 e as figuras: " + cod("python -m experimentos") + "."],
                  [cod("tests/"), "Suíte " + cod("unittest") + " (contrato comum às seis tabelas, funções, deduplicação)."],
                  [cod("entrega/"), "Roteiro da entrega: " + cod("python -m entrega") + " mostra o que falta e "
                   "refaz o que ficou desatualizado."]],
                 [5.2, 11.8]),
          Spacer(1, 4),
          p("Todas as tabelas guardam os dados numa " + cod("list") + " do Python (estrutura linear indexável), "
            "cujas células contêm objetos " + cod("Entrada(chave, dado, k)") + ", em que " + cod("k") + " é a chave "
            "já convertida em inteiro (guardada para não ser recalculada no rehash). A capacidade é sempre "
            "arredondada para um primo, o que melhora a divisão e garante que a sondagem quadrática e o duplo hash "
            "alcancem posições distintas. Exemplo de uso:"),
          codigo('from hashing import cria_tabela, por_nome\n'
                 't = cria_tabela("duplo", capacidade=1000, funcao=por_nome("multiplicacao"))\n'
                 't.insere(925000002, "Bruno")           # True: chave nova\n'
                 't.insere(925000002, "outro", se_existir="ignora")   # False: duplicata (colisão com chave igual)\n'
                 't.busca(925000002)  ->  "Bruno"         t.remove(925000002)  ->  "Bruno"')]

    # ============================================================ 3. FUNÇÕES
    s += [p("3. Funções de hash", H1),
          p("Todas recebem o inteiro " + cod("k") + " e o tamanho " + cod("m") + " e devolvem um índice em [0, m). "
            "As que usam números reais (multiplicação e raiz) foram feitas em aritmética inteira de ponto fixo, para "
            "não perder precisão com chaves grandes (um teste confere com o cálculo em ponto flutuante quando este "
            "é exato). r é o número de dígitos de m − 1."),
          tabela([["Função", "Fórmula", "Observação"],
                  ["divisão", "k mod m", "Simples; boa com m primo."],
                  ["multiplicação", "⌊m · frac(k·A)⌋, A = (√5 − 1)/2", "Knuth; A em ponto fixo de 64 bits. Pouco "
                   "sensível a m."],
                  ["dobra", "soma dos grupos de r dígitos de k, mod m", "Enlaçamento deslocado. Somas de poucos "
                   "grupos ocupam uma faixa estreita de valores (ver E1)."],
                  ["meio-quadrado", "r dígitos centrais de k², mod m", "Os dígitos do meio dependem de todos os "
                   "dígitos de k."],
                  ["extração", "dígitos de k em posições escolhidas, mod m", "Padrão: os r dígitos finais. Com "
                   "posições ruins (prefixo do DRE) gera muitas colisões (E3)."],
                  ["raiz", "⌊m · frac(√k)⌋", "√k em ponto fixo com " + cod("math.isqrt") + "."],
                  ["universal", "((a·k + b) mod p) mod m, p = 2<super>61</super> − 1",
                   "Carter–Wegman; a e b sorteados (com semente, reprodutível). " + cod("renovada()")
                   + " sorteia outra função da família: é a usada na troca automática."]],
                 [2.4, 6.2, 8.4])]

    # ============================================================ 4. COLISÕES
    s += [p("4. Tratamento de colisões", H1),
          tabela([["Método", "Como resolve", "Remoção", "Carga máx."],
                  ["Endereçamento aberto — linear", "h, h+1, h+2, … (agrupamento primário)", "lápide", "0,7"],
                  ["— quadrática", "h, h+1, h+4, h+9, …; com m primo, as (m+1)/2 primeiras posições são distintas",
                   "lápide", "0,5"],
                  ["— duplo hash", "h, h+p, h+2p, … com p = 1 + (k mod (m−2)); com m primo percorre a tabela toda",
                   "lápide", "0,7"],
                  ["Encadeamento exterior", "lista encadeada de nós por endereço; nunca enche", "retira o nó", "1,0"],
                  ["Encadeamento interior", "cadeias dentro da tabela (campo prox); porão de 16% usado primeiro "
                   "pelas colisões (Knuth, β ≈ 0,86); as cadeias podem se fundir", "lápide (mantém o prox)", "0,9"],
                  ["Baldes", "m baldes de c posições (padrão 4); balde cheio transborda para o seguinte; custo "
                   "contado em baldes acessados", "lápide", "0,8"]],
                 [3.7, 8.6, 2.6, 2.1]),
          Spacer(1, 4),
          p("<b>Lápides.</b> No endereçamento aberto, apagar uma posição quebraria a sequência de sondagem das chaves "
            "inseridas depois dela; por isso a remoção deixa uma marca " + cod("REMOVIDO") + " que a busca atravessa "
            "e a inserção reaproveita (depois de confirmar que a chave não existe mais adiante). Quando as lápides "
            "passam de 1/4 da tabela, ela é reconstruída. As lápides contam no fator de carga."),
          p("<b>Duplicata = colisão com chave igual.</b> Em todos os métodos, a rotina de colisão compara a chave nova "
            "com cada chave encontrada no caminho (primeiro o inteiro " + cod("k") + ", depois a chave original — "
            "chaves diferentes com o mesmo inteiro são uma colisão comum, não duplicata). Ao achar uma igual, chama "
            + cod("_trata_igual") + ", que conta a duplicata, avisa o observador " + cod("ao_duplicar")
            + " (usado pelo deduplicador para anotar a linha repetida) e aplica a política " + cod("se_existir")
            + ": " + cod('"erro"') + " (padrão), " + cod('"substitui"') + " ou " + cod('"ignora"') + "."),
          p("<b>Redimensionamento e troca de função.</b> Depois de cada inserção a tabela confere duas condições "
            "(" + cod("PoliticaRehash") + "): se o fator de carga passou do limite do método, dobra m (próximo primo) "
            "e reinsere tudo; se o fator de carga está bom mas a <b>média de sondagens das últimas 64 inserções</b> "
            "passou de " + cod("custo_max") + ", o problema é a função — a tabela mantém m e troca a função por "
            + cod("funcao.renovada()") + ". Cada rehash fica registrado em " + cod("tabela.eventos") + ".")]

    # ============================================================ 5. COMPLEXIDADE
    s += [p("5. Complexidade", H1),
          tabela([["Operação", "Caso médio (função boa, α limitado)", "Pior caso (todas no mesmo endereço)"],
                  ["insere / busca / remove", "O(1): custo esperado depende só de α (fórmulas de Knuth na seção 7)",
                   "O(n): percorre todas as chaves, como numa lista encadeada"],
                  ["rehash (redimensionar ou trocar função)", "O(n), mas raro: com crescimento geométrico, O(1) "
                   "amortizado por inserção", "O(n)"],
                  ["deduplicar n registros", "O(n) inserções de custo O(1) → O(n)", "O(n²)"],
                  ["deduplicar por ordenação (merge sort)", "O(n log n) comparações", "O(n log n)"]],
                 [4.6, 6.6, 5.8]),
          Spacer(1, 4),
          p("O custo de cada comparação também conta: na deduplicação a chave é uma tupla de textos, e comparar duas "
            "tuplas iguais exige comparar todos os campos. A tabela hash compara chaves só quando o inteiro "
            + cod("k") + " coincide; a ordenação compara tuplas O(n log n) vezes.")]

    # ============================================================ 6. DEDUPLICAÇÃO
    gab = re.search(r"Gabarito: (\{.*\})", _le(os.path.join(EVID, "e5_dedup_dataset.txt")))
    gab_txt = gab.group(1) if gab else ""

    g = json.loads(gab_txt) if gab_txt else {}
    s += [p("6. Deduplicação de dados", H1),
          p("<b>Dataset.</b> Por não haver no enunciado um dataset indicado, o grupo usa um CSV sintético de alunos "
            "(" + cod("dados/alunos.csv") + ": dre, nome, curso, ano_ingresso, cr), gerado com semente fixa por "
            + cod("dados/gerar_dataset.py") + ". Nomes e DREs são inventados: os DREs começam com 9, formato que não existe nos DREs reais, e as listas de sorteio não incluem nomes dos integrantes. O gerador também grava o gabarito "
            f"({cod('dados/alunos_gabarito.json')}): {num(g.get('registros', 0), 0)} linhas, "
            f"{num(g.get('unicos', 0), 0)} registros distintos e {num(g.get('duplicatas', 0), 0)} duplicatas, das "
            f"quais {num(g.get('duplicatas_exatas', 0), 0)} são cópias exatas e {num(g.get('duplicatas_de_formatacao', 0), 0)} "
            "diferem só em espaços ou maiúsculas/minúsculas (o que a normalização deve reconhecer)."
            if g else "<b>Dataset.</b> " + cod("dados/alunos.csv") + " (sintético, ver " + cod("dados/gerar_dataset.py") + ")."),
          p("<b>Algoritmo.</b> Cada registro é inserido com " + cod('se_existir="ignora"') + " e dado (número da "
            "linha, registro). Se a inserção devolve True, o registro é novo e vai para a saída; se devolve False, "
            "a rotina de colisão encontrou uma chave igual — é uma duplicata, anotada com a linha da primeira "
            "ocorrência. A saída preserva a ordem original. A tabela é criada com capacidade n/0,7 e a política "
            "de troca de função com " + cod("custo_max = 8") + "."),
          codigo("python -m aplicacoes.deduplicacao dados/alunos.csv saida/alunos_sem_duplicatas.csv\n"
                 "python -m aplicacoes.deduplicacao dados/alunos.csv saida.csv --colunas dre --metodo linear --funcao divisao")]

    # ============================================================ 7. DESEMPENHO
    ruim_e1 = max(e1, key=lambda r: float(r["sondagens_busca"]))
    n_e1 = e1[0]["n"]
    tipicos = [float(r["sondagens_busca"]) for r in e1 if r["funcao"] != "dobra"]
    dobra = {r["metodo"]: r for r in e1 if r["funcao"] == "dobra"}
    s += [p("7. Desempenho", H1),
          p("Ambiente de todas as medidas: " + esc(_le(os.path.join(EVID, "e1_funcoes_x_metodos.txt")).splitlines()[2]) + ". "
            "A medida principal é o número de <b>sondagens</b> (posições, nós ou baldes examinados), que não "
            "depende da máquina; os tempos são complementares."),
          p("7.1 E1 — funções × métodos", H2),
          p(f"{num(n_e1, 0)} DREs distintos inseridos com fator de carga 0,5, sem rehash, em cada uma das 42 "
            f"combinações. Fora a dobra, o custo médio de busca ficou entre {num(min(tipicos))} e {num(max(tipicos))} "
            "sondagens: com chaves como o DRE, qualquer função razoável espalha bem. A exceção é a <b>dobra</b>: "
            f"com sondagem linear, {num(ruim_e1['sondagens_busca'], 1)} sondagens em média (pior busca: "
            f"{num(ruim_e1['pior_busca'], 0)}). As somas de três grupos de dígitos ficam numa faixa estreita de "
            "valores, e o agrupamento primário da sondagem linear junta essas faixas num único bloco. A mesma "
            f"função custa {num(dobra['quadratica']['sondagens_busca'])} com sondagem quadrática, "
            f"{num(dobra['duplo']['sondagens_busca'])} com duplo hash, {num(dobra['exterior']['sondagens_busca'])} com "
            f"encadeamento exterior e {num(dobra['baldes']['sondagens_busca'])} com baldes: o método de colisão "
            "pode compensar parte de uma função ruim, e a linear é a que menos compensa."),
          figura("f1_funcoes_x_metodos.png", 12.5, "Figura 1 — custo médio de busca bem-sucedida (escala log de cores)."),
          p("7.2 E2 — custo × fator de carga", H2)]
    alfas = ["0.5000", "0.7000", "0.9000", "0.9500"]
    metodos = ["linear", "quadratica", "duplo", "exterior", "interior", "baldes"]
    idx = {(r["metodo"], r["alfa_alvo"]): r for r in e2}
    linhas = [["α"] + [NOMES_METODO[m] for m in metodos]]
    for a in alfas:
        linha = [num(a, 2)]
        for m in metodos:
            r = idx.get((m, a))
            if not r:
                linha.append("—")
            elif r["teorico"]:
                linha.append(f"{num(r['sondagens_busca'])} ({num(r['teorico'])})")
            else:
                linha.append(num(r["sondagens_busca"]))
        linhas.append(linha)
    lin95 = idx.get(("linear", "0.9500"))
    s += [p("Busca bem-sucedida com a função universal, medida (e prevista pelas fórmulas de Knuth: linear "
            "½(1 + 1/(1−α)), quadrática 1 − ln(1−α) − α/2 (agrupamento secundário), duplo hash "
            "(1/α)·ln(1/(1−α)), exterior 1 + α/2, interior 1 + (e<super>2α</super> − 1 − 2α)/(8α) + α/4; para "
            "baldes não há fórmula simples). A quadrática só é medida até α = 0,5: acima disso a sequência de "
            "sondagem não garante encontrar posição livre (por isso o limite de carga dela é 0,5)."),
          tabela(linhas, [1.4] + [2.6] * 6),
          Spacer(1, 4),
          p("As medidas seguem as curvas teóricas. Perto de α = 1 o endereçamento aberto linear explode "
            + (f"({num(lin95['sondagens_busca'])} medido contra {num(lin95['teorico'])} previsto em α = 0,95; a fórmula "
               "é assintótica e superestima numa tabela finita)" if lin95 else "")
            + ", enquanto os encadeamentos quase não mudam. Isso justifica os limites de carga da seção 4."),
          figura("f2_custo_x_carga.png", 12.5, "Figura 2 — medido (pontos) × fórmulas (linhas).")]

    fim = {r["cenario"]: r for r in e3 if r["n"] == max(e3, key=lambda x: int(x["n"]))["n"]}
    ini = {}
    for r in e3:
        ini.setdefault(r["cenario"], r)
    ev = e3ev[0] if e3ev else None
    s += [p("7.3 E3 — quando trocar a função de hash", H2),
          p("Encadeamento exterior com DREs, em três cenários: função boa (universal); função ruim — extração dos "
            "três primeiros dígitos do DRE, que só assumem poucos valores (\"9\" + ano de ingresso); e a mesma "
            "função ruim com a política de troca (" + cod("custo_max = 8") + "). O redimensionamento continua "
            "ativo nos três: o fator de carga fica dentro do limite, e mesmo assim a função ruim degrada."),
          tabela([["Cenário", f"sondagens/inserção (n={num(ini['boa']['n'], 0)})",
                   f"sondagens/inserção (n={num(fim['boa']['n'], 0)})", "maior cadeia (final)"]] +
                 [[c, num(ini[c]["sondagens_por_insercao"]), num(fim[c]["sondagens_por_insercao"]),
                   num(fim[c]["maior_cadeia"], 0)] for c in ("boa", "ruim", "ruim + politica")],
                 [4.0, 4.6, 4.6, 3.8]),
          Spacer(1, 4),
          p("Com a função ruim, o custo por inserção cresce <b>linearmente</b> com n — é o O(n) da lista "
            "encadeada que o enunciado aponta: a tabela vira poucas listas longas. "
            + (f"Com a política, a troca aconteceu com {num(ev['n'], 0)} chaves (m = {num(ev['m'], 0)}), quando a "
               f"média das últimas inserções chegou a {num(ev['custo_medio'], 1)} sondagens; a função passou de "
               f"{cod(ev['funcao_antes'])} para uma universal, e o custo voltou ao nível da função boa. "
               if ev else "")
            + "<b>Critério proposto:</b> trocar a função quando o custo médio recente passa de um limite (aqui, 8 "
            "sondagens) com o fator de carga abaixo do máximo — custo alto com carga alta pede mais espaço; "
            "custo alto com carga baixa indica uma função inadequada às chaves. Exceção observada nos testes: no "
            "duplo hash o passo vem de k, e não da função, então chaves com a mesma origem seguem sequências "
            "diferentes e a troca nem chega a ser necessária."),
          figura("f3_degradacao.png", 15, "Figura 3 — sondagens e tempo por inserção, em blocos de 500 inserções.")]

    # E4
    cruzamento = None
    for i, r in enumerate(e4):
        if all(float(x["hash_ms"]) <= float(x["ordenacao_ms"]) for x in e4[i:]):
            cruzamento = r
            break
    if cruzamento is None:
        tempo_e4 = "Nesta execução, a ordenação foi mais rápida em tempo até o maior tamanho medido."
    elif cruzamento is e4[0]:
        tempo_e4 = "Nesta execução, a tabela foi mais rápida em tempo em todos os tamanhos."
    else:
        tempo_e4 = (f"Nesta execução, a ordenação foi competitiva em tempo nos tamanhos menores, e a tabela passou à "
                    f"frente a partir de {num(cruzamento['registros'], 0)} registros (tempos variam entre execuções).")
    s += [p("7.4 E4 — deduplicação: tabela hash × ordenação", H2),
          p("Datasets sintéticos de tamanhos crescentes (25% de linhas duplicadas). Os dois métodos produziram "
            "exatamente a mesma saída em todos os tamanhos (conferido pelo experimento). Tempos medidos com o "
            "coletor de lixo desligado, como faz o " + cod("timeit") + ": com ele ligado, as coletas completas "
            "crescem com o número de objetos vivos e somavam ao tempo da tabela um custo que não é dela."),
          tabela([["registros", "hash: sondagens/registro", "ordenação: comparações/registro", "hash (ms)",
                   "ordenação (ms)"]] +
                 [[num(r["registros"], 0), num(r["hash_sondagens_por_registro"]),
                   num(r["ordenacao_comparacoes_por_registro"]), num(r["hash_ms"], 0), num(r["ordenacao_ms"], 0)]
                  for r in e4],
                 [2.6, 3.6, 4.2, 3.0, 3.6]),
          Spacer(1, 4),
          p(f"O trabalho por registro da tabela é constante (~{num(e4[-1]['hash_sondagens_por_registro'])} sondagens), "
            f"enquanto o da ordenação cresce com log n ({num(e4[0]['ordenacao_comparacoes_por_registro'], 1)} → "
            f"{num(e4[-1]['ordenacao_comparacoes_por_registro'], 1)} comparações por registro). Em tempo, cada inserção "
            "na tabela custa mais que uma comparação (conversão da chave em inteiro, cálculo da função, chamadas de "
            "método em Python), e o merge sort se beneficia de comparar tuplas em C. "
            + tempo_e4 + " "
            + "O que não depende da máquina é a contagem de operações: a diferença a favor da tabela cresce com n, "
            "como prevê a análise assintótica."),
          figura("f4_dedup_hash_x_ordenacao.png", 15, "Figura 4 — operações e tempo por registro (eixo x em escala log).")]

    # E5
    s += [p("7.5 E5 — o dataset da entrega com cada método", H2),
          tabela([["método", "lidos", "únicos", "duplicatas", "confere", "sondagens/inserção", "redim.", "trocas",
                   "tempo (ms)"]] +
                 [[NOMES_METODO[r["metodo"]], num(r["lidos"], 0), num(r["unicos"], 0), num(r["duplicatas"], 0),
                   "sim" if r["confere_gabarito"] == "True" else "<b>NÃO</b>", num(r["sondagens_por_insercao"]),
                   r["redimensionamentos"], r["trocas_de_funcao"], num(r["tempo_ms"], 0)] for r in e5],
                 [2.4, 1.6, 1.6, 1.8, 1.4, 2.6, 1.4, 1.4, 2.0]),
          Spacer(1, 4),
          p(("Os seis métodos encontram exatamente as duplicatas do gabarito, incluindo as variações de formato. "
             if all(r["confere_gabarito"] == "True" for r in e5) else
             "<b>Atenção: algum método não conferiu com o gabarito (ver tabela).</b> ")
            + (f"Trocas de função disparadas: {sum(int(r['trocas_de_funcao']) for r in e5)}. "
               if any(int(r["trocas_de_funcao"]) for r in e5) else
               "Nenhuma troca de função foi disparada (a universal espalha bem). ")
            + "A saída do encadeamento exterior "
            "está em " + cod("saida/alunos_sem_duplicatas.csv") + ".")]

    # ============================================================ 8. TESTES
    s += [p("8. Testes", H1),
          p(f"A suíte final tem <b>{n_final} testes, todos aprovados, nenhum pulado</b> (registro: "
            f"{cod('docs/evidencias/' + LOG_FINAL)}). Comando: " + cod("python -m unittest discover -s tests -t . -v")
            + ". O workflow " + cod(".github/workflows/testes.yml") + " roda a mesma suíte no GitHub Actions "
            "(Python 3.10 a 3.14) e gera os PDFs."),
          tabela([["Arquivo", "Testes", "O que cobre"],
                  [cod("test_tabelas_contrato.py"), str(por_arquivo.get("tests.test_tabelas_contrato", "")),
                   "O mesmo contrato para os seis métodos: inserção/busca/remoção, chave ausente, políticas de chave "
                   "repetida, observador de duplicatas, tipos de chave, todas as chaves no mesmo endereço, lápides, "
                   "crescimento, tabela cheia, modelo aleatório contra " + cod("dict") + " com as sete funções, "
                   "estatísticas e troca automática da função ruim."],
                  [cod("test_funcoes.py"), str(por_arquivo.get("tests.test_funcoes", "")),
                   "Intervalo e determinismo das sete funções, valores conhecidos, ponto fixo × ponto flutuante, "
                   "universal (semente e renovação), primos, conversão de chaves e independência do PYTHONHASHSEED "
                   "(subprocessos com sementes diferentes)."],
                  [cod("test_deduplicacao.py"), str(por_arquivo.get("tests.test_deduplicacao", "")),
                   "Normalização, chave por colunas, conferência com o gabarito, função ruim, merge sort, igualdade "
                   "hash × ordenação, CSV e linha de comando."],
                  [cod("test_entrega.py"), str(por_arquivo.get("tests.test_entrega", "")),
                   "Roteiro da entrega: impressão digital, estado, extração de prompts."]],
                 [4.2, 1.4, 11.4])]

    # ============================================================ 9. PROBLEMAS
    s += [p("9. Problemas e limitações", H1),
          p("• <b>Dataset sintético.</b> Permite conferir o resultado com um gabarito exato, mas não traz a "
            "variedade de um dado real (erros de digitação, acentos inconsistentes). A normalização trata só espaços "
            "e maiúsculas/minúsculas."),
          p("• <b>Tempo em Python.</b> O interpretador pesa mais na tabela (várias chamadas por inserção) do que no "
            "merge sort; a vantagem assintótica aparece no número de operações antes de aparecer no tempo (7.4)."),
          p("• <b>Critério de troca.</b> O limite " + cod("custo_max") + " e a janela de 64 inserções foram escolhidos "
            "pelos experimentos; outro domínio de chaves pode pedir outros valores.")]

    # ============================================================ 10. POST-MORTEM
    s += [p("10. Post-mortem do uso de IA", H1),
          p("Todo o código foi gerado com o assistente Claude Code (modelo Claude Opus), a partir dos prompts "
            "abaixo, e revisado pelo grupo. O código bruto, como saiu da IA antes de qualquer teste, foi guardado em "
            + cod("docs/evidencias/v0_codigo_bruto_ia/") + "; a diferença para o código final está em "
            + cod("docs/evidencias/diff_v0_para_final.patch") + "."),
          p("10.1 Prompts", H2)]
    entradas = prompts_registrados()
    if entradas:
        s.append(p(f"Texto literal, extraído dos registros do Claude Code ({cod('docs/evidencias/log_de_prompts_NN.md')}"
                   f", {len(entradas)} entradas). \"Resposta\" é a escolha do usuário numa pergunta de múltipla "
                   "escolha feita pela IA."))
        for titulo, texto in entradas:
            s += [p(f"<b>{esc(titulo)}</b>", CEL), codigo(literal(texto))]
    else:
        s.append(p("<b>Nenhum registro de prompts encontrado em docs/evidencias.</b>"))

    s += [p("10.2 Código bruto e revisão", H2),
          p(f"A suíte de testes (escrita junto com o código) foi executada contra o v0: <b>{n_v0} testes, "
            f"{len(falhas_v0)} falhas</b> ({cod('docs/evidencias/' + LOG_V0)}). A revisão encontrou:"),
          tabela([["#", "Achado", "Origem", "Correção"],
                  ["1", "Duplicata rejeitada com " + cod('se_existir="erro"') + " não era contada em "
                   + cod("stats.duplicatas") + " (6 falhas, uma por método).",
                   "teste (v0)", "Contagem movida para " + cod("_trata_igual") + ", onde a duplicata é detectada."],
                  ["2", "O teste esperava troca de função também no duplo hash; o custo ficou baixo e a troca não "
                   "aconteceu (1 falha).", "teste (v0)", "Era o <b>teste</b> que estava errado: no duplo hash o passo "
                   "vem de k. O teste passou a exigir que a troca não seja necessária."],
                  ["3", "O deduplicador guardava duas cópias de cada registro (uma na tabela, outra na saída).",
                   "revisão manual", "Uma só cópia, compartilhada."],
                  ["4", "A conversão de texto em inteiro (laço byte a byte em Python) consumia quase metade do "
                   "tempo da deduplicação.", "perfil de execução", cod("int.from_bytes(...) % p") + ", feito em C."],
                  ["5", "No E4, o tempo por registro da tabela crescia com n.", "análise do E4",
                   "Causa: coletas de lixo, não a tabela. Medição com o coletor desligado (como o "
                   + cod("timeit") + ")."],
                  ["6", "Os dados \"sintéticos\" não eram de fato inventados: o exemplo de uso e dois testes usavam o "
                   "DRE real de um integrante, e o gerador sorteava DREs no formato real (\"1\" + ano), que podem "
                   "coincidir com os de alunos de verdade.", "revisão do relatório",
                   "DREs fictícios começam com 9 (formato inexistente); exemplos e testes usam DREs e nomes "
                   "inventados; nomes dos integrantes fora das listas de sorteio."]],
                 [0.6, 6.4, 2.6, 7.4]),
          Spacer(1, 6),
          p("Trecho do v0 do achado 1 (a contagem só acontecia no ramo que não lança exceção):"),
          codigo(trecho_v0("hashing/base.py", "_trata_igual")),
          p("Trecho do v0 do achado 4:"),
          codigo(trecho_v0("hashing/chaves.py", "_texto_para_inteiro")),
          p("10.3 Justificativa da refatoração", H2),
          p("As correções 1 e 3 são de correção (a estatística mentia; a memória dobrava). A 4 foi motivada por "
            "medida: o perfil mostrou o gargalo, e a nova conversão é equivalente em propriedade (determinística e "
            "independente do PYTHONHASHSEED, o que os testes conferem) e cerca de 35% mais rápida no total. A 5 não "
            "mudou o algoritmo, só a forma de medir, e foi documentada no próprio experimento. Na 2, a IA havia "
            "escrito uma expectativa errada sobre o próprio código; a falha do teste revelou a propriedade do duplo "
            "hash discutida em 7.3. A 6 é de privacidade: dados de teste e de exemplo não devem expor dados reais de "
            "ninguém; a troca de prefixo não altera as conclusões dos experimentos (as funções e os métodos se "
            "comportam como antes)."),
          p("10.4 Avaliação", H2),
          p("A IA acelerou muito a parte repetitiva (seis tabelas com a mesma interface, experimentos, figuras, este "
            "relatório) e propôs uma arquitetura coerente. Os erros que deixou passar não seriam vistos sem testes "
            "e sem medir: uma estatística errada, uma expectativa de teste errada e um gargalo de desempenho. Nada "
            "foi aceito sem passar pela suíte e pelos experimentos.")]

    # ============================================================ 11. CONCLUSÃO
    s += [p("11. Conclusão", H1),
          p("A tabela de hashing implementada atende aos requisitos: estrutura linear indexável, chave escolhida "
            "(DRE ou registro inteiro), sete funções intercambiáveis e quatro famílias de tratamento de colisão, "
            "todas com a mesma interface e verificadas pelo mesmo contrato de testes. Na deduplicação, tratar a "
            "duplicata como colisão com chave igual resolve o problema numa única passada, com custo constante por "
            "registro, enquanto a ordenação cresce com log n. Os experimentos mostram também que a função de hash "
            "importa tanto quanto o método: com uma função inadequada às chaves, a tabela degrada para O(n), e a "
            "média móvel de sondagens com fator de carga baixo é um critério simples e eficaz para decidir trocar "
            "a função.")]
    return s


def gera(saida, flowables, titulo, primeira, demais):
    doc = SimpleDocTemplate(saida, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=2 * cm, title=titulo,
                            author=", ".join(n for n, _ in INTEGRANTES))
    doc.build(flowables, onFirstPage=primeira, onLaterPages=demais)
    print("gerado:", os.path.relpath(saida, RAIZ).replace(os.sep, "/"))


def main():
    # Cada PDF recebe flowables novos (um flowable do reportlab não deve ser reaproveitado entre documentos).
    gera(SAIDA_ROSTO, folha_de_rosto(), f"MAE014 - {AVALIACAO} - Folha de rosto", rodape_capa, rodape_capa)
    gera(SAIDA_RELATORIO, corpo(), f"MAE014 - {AVALIACAO} - Relatório de Análise Crítica",
         rodape_relatorio(0), rodape_relatorio(0))
    gera(SAIDA_COMPLETO, folha_de_rosto() + [PageBreak()] + corpo(),
         f"MAE014 - {AVALIACAO} - Relatório completo (folha de rosto + relatório)",
         rodape_capa, rodape_relatorio(1))


if __name__ == "__main__":
    main()
