"""E3: quando atualizar a função hash.

Encadeamento exterior, DREs inseridos em blocos. Três cenários:

* ``boa``: função universal;
* ``ruim``: extração dos 3 primeiros dígitos do DRE ("9" + ano de ingresso):
  só ~10 endereços possíveis, as listas crescem e a inserção vira O(n),
  como numa lista encadeada;
* ``ruim + política``: a mesma função ruim, com ``PoliticaRehash(custo_max)``.
  Quando a média móvel de sondagens passa do limite com carga baixa, a tabela
  troca a função (``renovada()`` → universal) e redistribui as chaves.

Registra, por bloco, a média de sondagens por inserção e o tempo do bloco.
"""
from hashing import Extracao, PoliticaRehash, TabelaEncadeamentoExterior, Universal

from .comum import Cronometro, ambiente, dres_unicos, grava_csv, grava_texto, progresso, tabela_texto

BLOCO = 500
CUSTO_MAX = 8


def cenarios():
    return {
        "boa": lambda: TabelaEncadeamentoExterior(capacidade=11, funcao=Universal(semente=3)),
        "ruim": lambda: TabelaEncadeamentoExterior(capacidade=11, funcao=Extracao(posicoes=[0, 1, 2])),
        "ruim + politica": lambda: TabelaEncadeamentoExterior(
            capacidade=11, funcao=Extracao(posicoes=[0, 1, 2]),
            politica=PoliticaRehash(custo_max=CUSTO_MAX, janela=64)),
    }


def executa(n: int = 10_000):
    chaves = dres_unicos(n)
    linhas, eventos = [], []
    for nome, fabrica in cenarios().items():
        tabela = fabrica()
        for ini in range(0, len(chaves), BLOCO):
            antes = tabela.stats.sondagens_insercao
            with Cronometro() as c:
                for dre in chaves[ini:ini + BLOCO]:
                    tabela.insere(dre, None)
            qtd = len(chaves[ini:ini + BLOCO])
            linhas.append({"cenario": nome, "n": len(tabela), "m": tabela.m,
                           "carga": round(tabela.fator_carga, 3),
                           "sondagens_por_insercao": (tabela.stats.sondagens_insercao - antes) / qtd,
                           "us_por_insercao": c.segundos * 1e6 / qtd,
                           "maior_cadeia": tabela.maior_cadeia()})
        for e in tabela.eventos:
            if e.tipo == "troca de funcao":
                eventos.append({"cenario": nome, "n": e.n, "m": e.m_antes, "custo_medio": e.custo_medio,
                                "funcao_antes": e.funcao_antes, "funcao_depois": e.funcao_depois})
        progresso(f"  E3: cenário '{nome}' concluído")
    campos = ["cenario", "n", "m", "carga", "sondagens_por_insercao", "us_por_insercao", "maior_cadeia"]
    grava_csv("e3_degradacao.csv", linhas, campos)
    if eventos:
        grava_csv("e3_eventos.csv", eventos)
    grava_texto("e3_degradacao.txt",
                f"E3 - degradação com função ruim e troca automática (encadeamento exterior)\n"
                f"Blocos de {BLOCO} inserções; política: custo_max={CUSTO_MAX} (janela 64)\n{ambiente()}\n\n"
                + tabela_texto(linhas, campos)
                + "\n\nTrocas de função:\n"
                + ("\n".join(f"  {e['cenario']}: n={e['n']}, custo médio {e['custo_medio']:.1f} -> "
                             f"{e['funcao_antes']} => {e['funcao_depois']}" for e in eventos) or "  nenhuma"))
    return linhas, eventos
