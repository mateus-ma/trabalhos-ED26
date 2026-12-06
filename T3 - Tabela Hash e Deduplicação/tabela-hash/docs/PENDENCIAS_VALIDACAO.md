# Pendências e decisões em aberto — Tarefa 07 (T3)

Controle interno (o relatório não menciona pendências). Ao resolver um item, marque-o aqui com a data e quem decidiu.

## Decisões do grupo
- [x] **P1 — Dataset.** O CSV sintético de alunos (`dados/gerar_dataset.py`, semente 2026, 25 000 linhas,
  5 000 duplicatas com gabarito exato) é o dataset final; não haverá dataset real. (usuário, 06/12/2026)
- [ ] **P2 — Chave de deduplicação.** Padrão: registro inteiro normalizado. Com `--colunas dre`, mantém o 1º registro
  de cada DRE (no dataset atual o resultado é o mesmo: 20 000 / 5 000).
- [x] **P3 — Nome.** "Tarefa 07", com o título do enunciado: "Tabela de Hashing" (`AVALIACAO`/`TITULO` em
  `docs/gerar_relatorio.py`). (usuário, 06/12/2026)
- [x] **P4 — Integrantes.** Os mesmos da T1. (usuário, 06/12/2026)
- [x] **P5 — Prazo.** O mesmo da T1: 06/12/2026 23h59. (usuário, 06/12/2026)

## Integração
- [ ] **I1 — Git do projeto.** O projeto ainda não é um repositório git (passo `git`). `git init`, commit e push
  dependem de autorização.
- [ ] **I2 — Repositório do grupo.** Decidido (usuário, 06/12/2026): o mesmo da T1, https://github.com/mateus-ma/trabalhos-ED26,
  pasta "T3 - Tabela Hash e Deduplicação". A pasta só contém o enunciado (`T3- Tabela Hash.pdf`, verificado em
  06/12/2026 em main, dev e desenvolvimento-t1). Proposta, igual à T1: subpasta `tabela-hash/` (não mistura com o PDF do
  enunciado), branch `t3-tabela-hash` + PR, workflow `t3-tabela-hash.yml` na raiz. Falta autorização para o push/PR.

## Revisão humana
- [ ] **R1** — Ler o relatório completo; conferir o post-mortem (§10) contra `docs/evidencias/`.
- [ ] **R2** — Conferir que os prompts em `log_de_prompts_NN.md` são todos os usados (se houver prompts de outras
  ferramentas ou sessões fora do Claude Code, acrescentar um novo arquivo, sem editar os existentes).
