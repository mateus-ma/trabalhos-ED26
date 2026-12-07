"""Os passos da entrega, na ordem, e o estado de cada um.

Cada passo é *automático* (o módulo executa e confere) ou *manual* (o módulo
mostra o que fazer; a pessoa confirma com ``python -m entrega marcar <passo>``).

O estado vai para ``entrega/estado.json``. Para cada passo concluído guarda-se
uma impressão digital (SHA-1) dos arquivos de que ele depende: se algum deles
mudar depois, o passo aparece como **desatualizado** e ``continuar`` o refaz.
Assim, alterar o código invalida testes, experimentos, figuras e relatório, nessa
ordem, sem precisar lembrar do que foi feito antes.
"""
import datetime as _dt
import difflib
import glob
import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

from . import prompts as _prompts

def _le(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVID = os.path.join(RAIZ, "docs", "evidencias")
V0 = os.path.join(EVID, "v0_codigo_bruto_ia")
ESTADO = os.path.join(RAIZ, "entrega", "estado.json")
LOG_TESTES = os.path.join(EVID, "execucao_02_suite_final.txt")
DIFF_V0 = os.path.join(EVID, "diff_v0_para_final.patch")
PDFS = {"folha_rosto.pdf": 1, "relatorio.pdf": None, "relatorio_completo.pdf": None}
PASTA_GRUPO = "T3 - Tabela Hash e Deduplicação/tabela-hash"
REPO_GRUPO = "https://github.com/mateus-ma/trabalhos-ED26"
EMAIL_PLANO_B = "milton@matematica.ufrj.br"
PRAZO = "06/12/2026 23h59"              # o mesmo da T1

CODIGO = ["hashing/*.py", "aplicacoes/*.py", "dados/gerar_dataset.py"]
EXPERIMENTOS = ["experimentos/*.py"]


# ------------------------------------------------------------------ utilidades
def _agora() -> str:
    return _dt.datetime.now().isoformat(timespec="seconds")


def arquivos(padroes: List[str]) -> List[str]:
    achados = set()
    for padrao in padroes:
        for c in glob.glob(os.path.join(RAIZ, padrao), recursive=True):
            if os.path.isfile(c) and "__pycache__" not in c:
                achados.add(os.path.relpath(c, RAIZ).replace(os.sep, "/"))
    return sorted(achados)


def impressao(padroes: List[str]) -> str:
    """SHA-1 dos arquivos (nome + conteúdo; CRLF tratado como LF, para valer em qualquer SO)."""
    h = hashlib.sha1()
    for rel in arquivos(padroes):
        h.update(rel.encode() + b"\0")
        with open(os.path.join(RAIZ, rel), "rb") as f:
            h.update(f.read().replace(b"\r\n", b"\n"))
        h.update(b"\0")
    return h.hexdigest()


def roda(args: List[str], log: Optional[str] = None, timeout: int = 3600) -> Tuple[int, str]:
    """Executa ``python <args>`` na raiz do projeto; devolve (código, saída)."""
    amb = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
    p = subprocess.run([sys.executable] + args, cwd=RAIZ, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=amb, timeout=timeout)
    saida = (p.stdout or "") + (p.stderr or "")
    if log:
        os.makedirs(os.path.dirname(log), exist_ok=True)
        with open(log, "w", encoding="utf-8", newline="\n") as f:
            f.write(saida.replace("\r\n", "\n"))
    return p.returncode, saida


def _ultimas(texto: str, n: int = 15) -> str:
    return "\n".join(texto.strip().splitlines()[-n:])


# ------------------------------------------------------------------ passos automáticos
def p_ambiente():
    problemas = []
    if sys.version_info < (3, 10):
        problemas.append(f"Python {sys.version.split()[0]}: é preciso 3.10 ou mais novo")
    for mod in ("matplotlib", "reportlab"):
        try:
            importlib.import_module(mod)
        except ImportError:
            problemas.append(f"falta {mod}: pip install -r requirements-dev.txt")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"Python {sys.version.split()[0]} ({sys.executable}); matplotlib e reportlab presentes"


def p_dataset():
    from dados.gerar_dataset import grava
    grava()
    with open(os.path.join(RAIZ, "dados", "alunos_gabarito.json"), encoding="utf-8") as f:
        g = json.load(f)
    return True, f"dados/alunos.csv: {g}"


def p_testes():
    cod, saida = roda(["-m", "unittest", "discover", "-s", "tests", "-t", ".", "-v"], log=LOG_TESTES)
    m = re.search(r"Ran (\d+) tests?", saida)
    pulados = re.search(r"skipped=(\d+)", saida)
    if cod != 0 or not m:
        return False, "a suíte falhou; veja " + os.path.relpath(LOG_TESTES, RAIZ) + "\n" + _ultimas(saida)
    if pulados:
        return False, f"{pulados.group(1)} teste(s) pulado(s): instale requirements-dev.txt e rode de novo"
    return True, f"{m.group(1)} testes, todos passaram (registro: {os.path.relpath(LOG_TESTES, RAIZ)})"


def p_experimentos():
    cod, saida = roda(["-m", "experimentos", "e1", "e2", "e3", "e4", "e5"])
    if cod != 0:
        return False, _ultimas(saida)
    return True, "E1 a E5 gravados em docs/evidencias/e*.csv|txt"


def p_figuras():
    cod, saida = roda(["-m", "experimentos", "figuras"])
    if cod != 0:
        return False, _ultimas(saida)
    return True, f"{len(glob.glob(os.path.join(RAIZ, 'docs', 'figuras', '*.png')))} figuras em docs/figuras"


def p_posmortem():
    """Diferença entre o código bruto gerado pela IA (v0) e o código final."""
    if not os.path.isdir(V0):
        return False, "falta o snapshot docs/evidencias/v0_codigo_bruto_ia (não pode ser recriado)"
    blocos, alterados, linhas_mais, linhas_menos = [], 0, 0, 0
    for antigo in sorted(glob.glob(os.path.join(V0, "**", "*.py"), recursive=True)):
        rel = os.path.relpath(antigo, V0).replace(os.sep, "/")
        atual = os.path.join(RAIZ, rel)
        a = _le(antigo).replace("\r\n", "\n").splitlines(keepends=True)
        b = (_le(atual).replace("\r\n", "\n").splitlines(keepends=True)
             if os.path.exists(atual) else [])
        d = list(difflib.unified_diff(a, b, f"v0/{rel}", f"final/{rel}"))
        if d:
            alterados += 1
            linhas_mais += sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
            linhas_menos += sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
            blocos.append("".join(x if x.endswith("\n") else x + "\n" for x in d))
    with open(DIFF_V0, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(blocos))
    return True, (f"{alterados} arquivo(s) alterado(s) desde o v0: +{linhas_mais} / -{linhas_menos} linhas "
                  f"({os.path.relpath(DIFF_V0, RAIZ)})")


def p_prompts():
    caminho, novos, total = _prompts.atualiza_registro(RAIZ, EVID)
    existentes = _prompts.registros_existentes(EVID)
    if not existentes:
        return False, ("nenhum registro do Claude Code encontrado. Crie docs/evidencias/log_de_prompts_01.md "
                       "com os prompts literais (não invente) e rode de novo")
    nomes = ", ".join(os.path.basename(x) for x in existentes)
    if caminho:
        return True, f"{novos} prompt(s) novo(s) gravado(s) em {os.path.basename(caminho)}; registros: {nomes}"
    return True, f"nenhum prompt novo ({total} encontrados nos registros); registros: {nomes}"


def p_relatorio():
    cod, saida = roda(["-m", "docs.gerar_relatorio"])
    if cod != 0:
        return False, _ultimas(saida)
    return True, " ".join(l for l in saida.splitlines() if l.startswith("gerado:"))


def paginas_pdf(caminho: str) -> int:
    with open(caminho, "rb") as f:
        return len(re.findall(rb"/Type\s*/Page(?![s\w])", f.read()))


def p_verificacao():
    problemas, info = [], []
    for nome, esperado in PDFS.items():
        c = os.path.join(RAIZ, "docs", nome)
        if not os.path.exists(c):
            problemas.append(f"falta docs/{nome}")
            continue
        n = paginas_pdf(c)
        info.append(f"{nome}: {n} pág.")
        if esperado and n != esperado:
            problemas.append(f"{nome} tem {n} páginas (esperado {esperado})")
    fonte = _le(os.path.join(RAIZ, "docs", "gerar_relatorio.py"))
    for marca in ("TODO", "A PREENCHER", "XXX"):
        if re.search(rf"\b{marca}\b", fonte):          # palavra inteira (METODO não conta)
            problemas.append(f"docs/gerar_relatorio.py contém '{marca}'")
    if not _prompts.registros_existentes(EVID):
        problemas.append("sem registro de prompts (post-mortem incompleto)")
    if problemas:
        return False, "; ".join(problemas)
    return True, "; ".join(info)


def p_git():
    """Só confere; nunca faz commit nem push."""
    if not os.path.isdir(os.path.join(RAIZ, ".git")):
        return False, ("o projeto ainda não é um repositório git. Quando o grupo autorizar:\n"
                       "  git init -b main && git add . && git commit -m \"Tarefa 07: tabela hash e deduplicação\"\n"
                       "  (a publicação é feita por subtree no repositório do grupo: passo 'publicacao')")
    cod, saida = _git(["status", "--porcelain"])
    if saida.strip():
        return False, "há alterações sem commit:\n" + saida.rstrip() + "\nrevise, faça o commit e rode de novo"
    _, ramo = _git(["status", "-sb"])
    if "ahead" in ramo.splitlines()[0]:
        return False, "há commits que ainda não foram enviados (git push)"
    # Sem remoto próprio é válido: a T3 é publicada por subtree no repositório do grupo.
    remoto = "enviada ao remoto" if "..." in ramo.splitlines()[0] else "sem remoto próprio (publicação via subtree)"
    _, cabeca = _git(["log", "-1", "--format=%h %s"])
    return True, f"árvore limpa, {remoto}; HEAD = {cabeca.strip()}"


def _git(args):
    p = subprocess.run(["git"] + args, cwd=RAIZ, capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return p.returncode, p.stdout + p.stderr


# ------------------------------------------------------------------ definição dos passos
@dataclass
class Passo:
    nome: str
    titulo: str
    executa: Optional[Callable[[], Tuple[bool, str]]] = None     # None = manual
    entradas: List[str] = field(default_factory=list)            # padrões glob (impressão digital)
    saidas: List[str] = field(default_factory=list)              # precisam existir para valer "ok"
    instrucoes: str = ""
    sempre: bool = False      # refeito a cada "continuar" (verificações do estado externo, como o git)

    @property
    def manual(self) -> bool:
        return self.executa is None


PASSOS: List[Passo] = [
    Passo("ambiente", "Python 3.10+ com matplotlib e reportlab", p_ambiente,
          entradas=["requirements*.txt"],
          instrucoes="python -m venv .venv && .venv\\Scripts\\activate && pip install -r requirements-dev.txt"),
    Passo("dataset", "Gera o dataset sintético dados/alunos.csv (semente fixa) e o gabarito", p_dataset,
          entradas=["dados/gerar_dataset.py"], saidas=["dados/alunos.csv", "dados/alunos_gabarito.json"]),
    Passo("testes", "Suíte completa (unittest), sem falhas nem testes pulados", p_testes,
          entradas=CODIGO + EXPERIMENTOS + ["tests/*.py", "entrega/*.py", "dados/alunos.csv"],
          saidas=[os.path.relpath(LOG_TESTES, RAIZ)]),
    Passo("experimentos", "Experimentos E1 a E5 (resultados em docs/evidencias)", p_experimentos,
          entradas=CODIGO + EXPERIMENTOS + ["dados/alunos.csv"],
          saidas=["docs/evidencias/e1_funcoes_x_metodos.csv", "docs/evidencias/e5_dedup_dataset.csv"]),
    Passo("figuras", "Figuras f1 a f4 a partir dos resultados", p_figuras,
          entradas=["experimentos/figuras.py", "docs/evidencias/e*.csv"],
          saidas=["docs/figuras/f1_funcoes_x_metodos.png", "docs/figuras/f4_dedup_hash_x_ordenacao.png"]),
    Passo("posmortem", "Diferença entre o código bruto da IA (v0) e o final", p_posmortem,
          entradas=CODIGO + EXPERIMENTOS + ["docs/evidencias/v0_codigo_bruto_ia/**/*.py"],
          saidas=[os.path.relpath(DIFF_V0, RAIZ)]),
    Passo("prompts", "Registro literal dos prompts (docs/evidencias/log_de_prompts_NN.md)", p_prompts,
          sempre=True),
    Passo("relatorio", "Gera folha de rosto, relatório e relatório completo (PDF)", p_relatorio,
          entradas=["docs/gerar_relatorio.py", "docs/evidencias/**/*", "docs/figuras/*.png"],
          saidas=["docs/" + n for n in PDFS]),
    Passo("verificacao", "Confere os PDFs (páginas, marcas pendentes, registro de prompts)", p_verificacao,
          entradas=["docs/*.pdf", "docs/gerar_relatorio.py"]),
    Passo("revisao", "Revisão humana do relatório e das decisões em aberto",
          instrucoes=("1. Leia docs/relatorio_completo.pdf inteiro.\n"
                      "2. Confira nomes, DREs, disciplina e link na folha de rosto (topo de docs/gerar_relatorio.py).\n"
                      "3. Resolva o que ainda estiver aberto em docs/PENDENCIAS_VALIDACAO.md (ex.: chave de "
                      "deduplicação).\n"
                      "4. Se mudar algo, rode 'python -m entrega continuar' (os passos afetados são refeitos).\n"
                      "5. Confirme com: python -m entrega marcar revisao \"<quem revisou>\"")),
    Passo("git", "Repositório git limpo e enviado ao remoto (só confere: nunca faz commit)", p_git, sempre=True),
    Passo("publicacao", "Publicação no repositório do grupo (branch + pull request)",
          instrucoes=(f"Repositório do grupo: {REPO_GRUPO}\n"
                      f"Pasta sugerida: \"{PASTA_GRUPO}\" (mesmo modelo da T1).\n"
                      "  git clone {repo} grupo && cd grupo && git switch -c t3-tabela-hash\n"
                      "  git subtree add --prefix=\"{pasta}\" <caminho ou URL deste repositório> main\n"
                      "  (se o CI for desejado: copie .github/workflows/testes.yml para a raiz do grupo como\n"
                      "   t3-tabela-hash.yml, com working-directory apontando para a pasta)\n"
                      "  git push -u origin t3-tabela-hash  -> abra o pull request no GitHub\n"
                      "Não sobrescreva o trabalho dos colegas. Confirme com: python -m entrega marcar publicacao "
                      "\"<link do PR>\"").replace("{repo}", REPO_GRUPO).replace("{pasta}", PASTA_GRUPO)),
    Passo("ava", "Postagem no AVA",
          instrucoes=("Cada integrante posta docs/folha_rosto.pdf; um integrante posta docs/relatorio.pdf "
                      "(ou relatorio_completo.pdf) com o link do repositório.\n"
                      f"Plano B, se o AVA falhar: enviar por e-mail para {EMAIL_PLANO_B}.\n"
                      "Confirme com: python -m entrega marcar ava \"<data/hora e quem postou>\"")),
]
POR_NOME: Dict[str, Passo] = {p.nome: p for p in PASSOS}


# ------------------------------------------------------------------ estado
def carrega_estado(caminho: Optional[str] = None) -> Dict[str, dict]:
    caminho = caminho or ESTADO
    if not os.path.exists(caminho):
        return {}
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def salva_estado(estado: Dict[str, dict], caminho: Optional[str] = None) -> None:
    caminho = caminho or ESTADO
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(estado, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    os.replace(tmp, caminho)


def situacao(passo: Passo, estado: Dict[str, dict]) -> str:
    """'pendente' | 'ok' | 'desatualizado' | 'falhou'."""
    reg = estado.get(passo.nome)
    if not reg:
        return "pendente"
    if reg.get("status") == "falhou":
        return "falhou"
    if passo.entradas and reg.get("impressao") != impressao(passo.entradas):
        return "desatualizado"
    if any(not os.path.exists(os.path.join(RAIZ, s)) for s in passo.saidas):
        return "desatualizado"
    return "ok"


def executa(passo: Passo, estado: Dict[str, dict]) -> bool:
    if passo.manual:
        raise ValueError(f"'{passo.nome}' é manual: use 'marcar'")
    try:
        ok, mensagem = passo.executa()
    except Exception as e:                       # registra e segue para o relato
        ok, mensagem = False, f"{type(e).__name__}: {e}"
    estado[passo.nome] = {"status": "ok" if ok else "falhou", "quando": _agora(), "mensagem": mensagem,
                          "impressao": impressao(passo.entradas) if passo.entradas else None}
    salva_estado(estado)
    return ok


def marca(passo: Passo, estado: Dict[str, dict], nota: str = "") -> None:
    estado[passo.nome] = {"status": "ok", "quando": _agora(), "mensagem": nota or "confirmado manualmente",
                          "impressao": impressao(passo.entradas) if passo.entradas else None}
    salva_estado(estado)


def desmarca(passo: Passo, estado: Dict[str, dict]) -> None:
    estado.pop(passo.nome, None)
    salva_estado(estado)
