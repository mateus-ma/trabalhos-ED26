"""Extrai, literalmente, os prompts usados no desenvolvimento da T3 dos registros do Claude Code.

Os registros ficam em ``~/.claude/projects/<pasta>/*.jsonl`` (uma linha JSON por
mensagem). São considerados:

* mensagens digitadas pelo usuário (``origin.kind == "human"``), sem os blocos
  que o editor anexa automaticamente (``<system-reminder>``, ``<ide_...>``);
* respostas do usuário às perguntas de múltipla escolha (ferramenta
  ``AskUserQuestion``), que também orientaram o código.

Resumos automáticos de contexto (``isCompactSummary``) e saídas de ferramentas
não são prompts e ficam de fora. Nada é reescrito: o texto vai para o arquivo
exatamente como foi enviado.

Os prompts já registrados em ``docs/evidencias/log_de_prompts_*.md`` (pelo id da mensagem) não são
repetidos; prompts novos vão para um arquivo novo (``log_de_prompts_NN.md``),
seguindo a convenção da T1 (registros nunca são editados depois de criados).
"""
import glob
import json
import os
import re
from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional

# Primeira mensagem da T3 (a sessão começou no projeto da T1).
INICIO_T3 = "2026-12-06T21:41:37Z"
PREFIXO = "log_de_prompts_"
_ABSOLUTO_WINDOWS = re.compile(r"^[A-Za-z]:[\\/]")
_ANEXOS = re.compile(r"<(system-reminder|ide_[a-z_]+)>.*?</\1>", re.S)


def _le(caminho):
    with open(caminho, encoding="utf-8") as f:
        return f.read()


@dataclass
class Prompt:
    quando: str          # ISO 8601 (UTC), como no registro
    tipo: str            # "mensagem" | "resposta"
    texto: str
    sessao: str
    uuid: str


def pasta_de_projeto(caminho: str) -> str:
    """Nome da pasta que o Claude Code usa para um diretório de trabalho.

    Um caminho já absoluto no estilo Windows (``c:\\...``) é usado como está: no Linux,
    ``os.path.abspath`` o trataria como relativo e prefixaria o diretório atual.
    """
    if not _ABSOLUTO_WINDOWS.match(caminho):
        caminho = os.path.abspath(caminho)
    return re.sub(r"[^A-Za-z0-9]", "-", caminho)


def pastas_candidatas(raiz_t3: str, base: Optional[str] = None) -> List[str]:
    """Registros da pasta da T1 (onde a T3 começou) e da própria T3."""
    base = base or os.path.join(os.path.expanduser("~"), ".claude", "projects")
    if not os.path.isdir(base):
        return []
    alvos = {pasta_de_projeto(raiz_t3).lower(),
             pasta_de_projeto(os.path.join(os.path.dirname(raiz_t3), "tarefa05-estruturas-lineares")).lower()}
    return sorted(os.path.join(base, d) for d in os.listdir(base) if d.lower() in alvos)


def _texto_de(conteudo) -> str:
    if isinstance(conteudo, str):
        partes = [conteudo]
    else:
        partes = [x.get("text", "") for x in conteudo if isinstance(x, dict) and x.get("type") == "text"]
    texto = "\n".join(_ANEXOS.sub("", p) for p in partes)
    return texto.strip()


def _normaliza_iso(ts: str) -> str:
    return re.sub(r"\.\d+", "", ts or "")


def le_registro(linhas: Iterable[str], inicio: str = INICIO_T3) -> List[Prompt]:
    perguntas = set()                 # ids de chamadas AskUserQuestion
    saida = []
    for linha in linhas:
        try:
            d = json.loads(linha)
        except ValueError:
            continue
        msg = d.get("message") or {}
        conteudo = msg.get("content")
        if d.get("type") == "assistant" and isinstance(conteudo, list):
            for x in conteudo:
                if isinstance(x, dict) and x.get("type") == "tool_use" and x.get("name") == "AskUserQuestion":
                    perguntas.add(x.get("id"))
            continue
        if d.get("type") != "user" or d.get("isCompactSummary") or d.get("isMeta"):
            continue
        quando = _normaliza_iso(d.get("timestamp"))
        if quando < inicio:
            continue
        base = dict(quando=quando, sessao=d.get("sessionId", ""), uuid=d.get("uuid", ""))
        if (d.get("origin") or {}).get("kind") == "human":
            texto = _texto_de(conteudo)
            if texto:
                saida.append(Prompt(tipo="mensagem", texto=texto, **base))
        elif isinstance(conteudo, list):
            for x in conteudo:
                if isinstance(x, dict) and x.get("type") == "tool_result" and x.get("tool_use_id") in perguntas:
                    texto = _texto_de(x.get("content") or "")
                    if texto:
                        saida.append(Prompt(tipo="resposta", texto=texto, **base))
    return saida


def coleta(pastas: Iterable[str], inicio: str = INICIO_T3) -> List[Prompt]:
    vistos: Dict[str, Prompt] = {}
    for pasta in pastas:
        for arquivo in glob.glob(os.path.join(pasta, "*.jsonl")):
            with open(arquivo, encoding="utf-8") as f:
                for p in le_registro(f, inicio):
                    vistos.setdefault(f"{p.uuid}:{p.tipo}:{p.texto}", p)
    return sorted(vistos.values(), key=lambda p: p.quando)


# ------------------------------------------------------------------ arquivos de registro
def registros_existentes(pasta_evid: str) -> List[str]:
    return sorted(glob.glob(os.path.join(pasta_evid, PREFIXO + "[0-9][0-9].md")))


def ids_registrados(pasta_evid: str) -> List[str]:
    """Identificadores (``id `...` ``) das entradas já gravadas, na ordem dos arquivos."""
    ids = []
    for arquivo in registros_existentes(pasta_evid):
        ids += re.findall(r"^Sessão `[^`]*` · id `([^`]+)`", _le(arquivo), re.M)
    return ids


def _cerca(texto: str) -> str:
    n = 4
    while "~" * n in texto:
        n += 1
    return "~" * n


def formata(prompts: List[Prompt], numero_arquivo: int, primeiro: int) -> str:
    linhas = [f"# Registro de prompts {numero_arquivo:02d} — Tarefa 07 (T3, Tabela de Hashing)", "",
              "Extraído automaticamente dos registros do Claude Code por `python -m entrega rodar prompts` "
              "(módulo `entrega/prompts.py`). O texto de cada prompt é literal; os blocos que o editor "
              "anexa sozinho (`<system-reminder>`, `<ide_...>`) foram retirados. \"Resposta\" é a escolha "
              "do usuário numa pergunta de múltipla escolha feita pela IA.", ""]
    for i, p in enumerate(prompts, primeiro):
        rotulo = "Prompt" if p.tipo == "mensagem" else "Resposta"
        cerca = _cerca(p.texto)
        linhas += [f"## {rotulo} {i} — {p.quando.replace('T', ' ').rstrip('Z')} UTC", "",
                   f"Sessão `{p.sessao[:8]}` · id `{p.uuid}:{p.tipo}`", "", cerca, p.texto, cerca, ""]
    return "\n".join(linhas)


def atualiza_registro(raiz_t3: str, pasta_evid: str, pastas: Optional[List[str]] = None):
    """Grava os prompts novos num novo ``log_de_prompts_NN.md``. Devolve (arquivo|None, n_novos, n_total)."""
    pastas = pastas if pastas is not None else pastas_candidatas(raiz_t3)
    todos = coleta(pastas)
    ja = ids_registrados(pasta_evid)
    novos = [p for p in todos if f"{p.uuid}:{p.tipo}" not in set(ja)]
    if not novos:
        return None, 0, len(todos)
    existentes = registros_existentes(pasta_evid)
    numero = len(existentes) + 1
    caminho = os.path.join(pasta_evid, f"{PREFIXO}{numero:02d}.md")
    os.makedirs(pasta_evid, exist_ok=True)
    with open(caminho, "w", encoding="utf-8", newline="\n") as f:
        f.write(formata(novos, numero, len(ja) + 1))
    return caminho, len(novos), len(todos)
