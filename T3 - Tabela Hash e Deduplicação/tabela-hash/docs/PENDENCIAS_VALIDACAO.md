# Pendências e decisões em aberto — Tarefa 07 (T3)

Controle interno (o relatório não menciona pendências). Ao resolver um item, marque-o aqui com a data e quem decidiu.

## Decisões do grupo
- [x] **P1 — Dataset.** O CSV sintético de alunos (`dados/gerar_dataset.py`, semente 2026, 25 000 linhas,
  5 000 duplicatas com gabarito exato) é o dataset final; não haverá dataset real. (usuário, 06/12/2026)
- [x] **P2 — Chave de deduplicação.** Padrão mantido: registro inteiro normalizado. Com `--colunas dre`, mantém o 1º
  registro de cada DRE (no dataset atual o resultado é o mesmo: 20 000 / 5 000). (Ramon, 06/12/2026)
- [x] **P3 — Nome.** "Tarefa 07", com o título do enunciado: "Tabela de Hashing" (`AVALIACAO`/`TITULO` em
  `docs/gerar_relatorio.py`). (usuário, 06/12/2026)
- [x] **P4 — Integrantes.** Os mesmos da T1. (usuário, 06/12/2026)
- [x] **P5 — Prazo.** O mesmo da T1: 06/12/2026 23h59. (usuário, 06/12/2026)

## Integração
- [x] **I1 — Git do projeto.** Repositório local criado (commit inicial `b93bf83`, branch `main`, sem remoto próprio:
  a publicação é por subtree). (06/12/2026)
- [x] **I2 — Repositório do grupo.** O mesmo da T1, https://github.com/mateus-ma/trabalhos-ED26, pasta
  "T3 - Tabela Hash e Deduplicação/tabela-hash" (subtree), branch `t3-tabela-hash`, workflow na raiz restrito à pasta.
  PR #2 (`t3-tabela-hash` -> `main`) aberto. O CI falhava no Ubuntu (`pasta_de_projeto` com caminho do Windows);
  corrigido em 06/12/2026 e aprovado nos 6 jobs (Ubuntu 3.10–3.14, Windows 3.12). Atualizar com `git subtree pull`.
- [ ] **I3 — Aceite do PR #2** no repositório do grupo (decisão do grupo).

## Revisão humana
- [x] **R1** — Ler o relatório completo; conferir o post-mortem (§10) contra `docs/evidencias/`. (Ramon, 06/12/2026)
- [x] **R2** — Conferir que os prompts em `log_de_prompts_NN.md` são todos os usados (se houver prompts de outras
  ferramentas ou sessões fora do Claude Code, acrescentar um novo arquivo, sem editar os existentes). Não houve
  prompts fora do Claude Code. (Ramon, 06/12/2026)
