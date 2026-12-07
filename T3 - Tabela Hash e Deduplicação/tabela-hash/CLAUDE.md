# Tarefa 07 (T3) — Tabela de Hashing e Deduplicação (MAE014, UFRJ)

Python, só biblioteca padrão no núcleo. Base: Python 3.12 (`.python-version`).
Ambiente: `.venv` + `pip install -r requirements-dev.txt` (matplotlib + reportlab).

## COMECE AQUI (inclusive depois de perder o contexto)
`python -m entrega` mostra o estado de cada passo e o próximo a fazer; `python -m entrega continuar` executa os
automáticos pendentes/desatualizados. Estado local em `entrega/estado.json` (não versionado).
Decisões em aberto: `docs/PENDENCIAS_VALIDACAO.md`. Requisito -> código -> teste: `docs/CHECKLIST_ENTREGA.md`.

## Decisões tomadas (pedido do usuário em 06/12/2026)
- Implementar as principais funções de tratamento de colisão: linear, quadrática, duplo hash, encadeamento exterior,
  interior (coalescido, porão 16%) e baldes — todas com a mesma API (`TabelaHash`).
- "A duplicata em questão é justamente a colisão": duplicata = colisão com chave IGUAL, tratada em `_trata_igual`
  (`se_existir` = erro | substitui | ignora, observador `ao_duplicar`).
- A comparação de desempenho mede QUANDO TROCAR A FUNÇÃO HASH: `PoliticaRehash(custo_max, janela)` troca a função
  (`renovada()` -> Universal) quando a média de sondagens das últimas inserções passa do limite com carga baixa (E3).
- Mesmo modelo de projeto da T1 (relatório reportlab, evidências, v0 do código bruto, CI).
- Dataset: o sintético (`dados/gerar_dataset.py`) é o FINAL; não haverá dataset real.
- Nome: "Tarefa 07 - Tabela de Hashing", como no enunciado. Integrantes e dados da folha de rosto = os da T1.
- Prazo: o mesmo da T1, 06/12/2026 23h59.
- Repositório do grupo: o mesmo da T1 (https://github.com/mateus-ma/trabalhos-ED26), pasta
  "T3 - Tabela Hash e Deduplicação" (hoje só tem o PDF do enunciado). Proposta: subpasta `tabela-hash/` via subtree,
  branch `t3-tabela-hash` + PR (como a T1). Push/PR só com autorização.

## Convenções
- Chave -> inteiro por `hashing/chaves.py` (nunca `hash()` do Python: PYTHONHASHSEED). Capacidade sempre primo.
- Números do relatório vêm SEMPRE de docs/evidencias (gerados); nunca digitar números no gerador.
- `docs/evidencias/v0_codigo_bruto_ia/` e `execucao_01_testes_contra_v0.txt` são históricos: NÃO alterar.
- Prompts: extraídos literalmente dos registros do Claude Code pelo passo `prompts` (novo arquivo
  `log_de_prompts_NN.md` a cada lote). NÃO inventar prompts nem editar registros existentes.
- Commit, push, merge, PR: só com autorização explícita do usuário. O roteiro só verifica.
- Não sobrescrever trabalho dos colegas no repositório do grupo (https://github.com/mateus-ma/trabalhos-ED26).
- Sempre rodar a suíte inteira depois de mexer em `hashing/` (o roteiro faz isso).

## Projeto irmão
T1 (Tarefa 05) em `../tarefa05-estruturas-lineares` — mesmo modelo; o gerador de relatório da T3 foi derivado dele.
