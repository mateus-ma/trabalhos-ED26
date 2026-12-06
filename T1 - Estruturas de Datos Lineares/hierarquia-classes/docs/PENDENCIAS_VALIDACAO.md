# Pendências e validações — Tarefa 05 (documento interno)

Documento de controle **interno**: não faz parte do relatório acadêmico (`docs/relatorio.pdf`).
Registra o que ainda precisa ser conferido, o que já foi validado e as decisões que explicam
por que uma pendência foi encerrada.

- Prazo de entrega (confirmado pelo grupo; não consta no enunciado): **06/12/2026, 23h59**.
- Última auditoria: 06/12/2026, na auditoria funcional do editor de figuras (após a revisão editorial do relatório).
- Situações possíveis: **pendente** · **validada** (conferida e correta) · **resolvida** (havia um problema e ele foi tratado).

Resumo das pendências abertas: A4, A8, B10, C4, C7, D3, D4, D5, D7, D10.

---

## A. Validações técnicas

| # | Descrição | Por que verificar | Evidência / arquivo | Situação | Ação para encerrar |
|---|---|---|---|---|---|
| A1 | Sweep (deslizamento de lado): interpretação e exemplo `[(0,0),(1,1),(2,-1),(3,2),(4,3),(5,1)]` | Era a principal dúvida de interpretação do enunciado | `aplicacoes/figura.py` (`desliza_lado`), Figura 2 do enunciado, `docs/evidencias/exemplo_sweep_alternativo*.png`, relatório §5 | **Validada** pelo usuário em 06/12/2026 | — |
| A2 | Concatenação de figuras corresponde à Figura 1 do enunciado | A Figura 1 mostra quadrados **desalinhados**; o relatório só ilustra quadrados lado a lado | Execução em memória: quadrados `(0,0)-(2,2)` e `(3,1)-(5,3)`, arestas 1 e 3 → 8 vértices, ligações `(2,0)→(3,1)` e `(3,3)→(2,2)`; `tests/test_figuras.py` | **Validada** (conferência técnica nesta auditoria) | — |
| A3 | Suíte completa: **293 testes**, 0 falhas, 0 pulados (eram 278 antes da interface de terminal) | Exigência de reprodutibilidade | `docs/evidencias/execucao_04_suite_atual.txt` (3.12), `docs/evidencias/execucao_05_versoes_python_suite_atual.txt` (3.10–3.14). Os registros 01–03 (278 testes) ficam como histórico: o 01 e o 02 sustentam a comparação v0 × v1 do post-mortem (§10.5) | **Validada** | — |
| A4 | Rótulo da saída do benchmark diz "posição n-1", mas o código mede **n-2** | Inconsistência entre a saída e o código (o relatório usa n-2, que é o valor correto) | `exemplos/benchmark.py:41-45`, `docs/evidencias/benchmark.txt` | **Pendente** (cosmético) | Corrigir o rótulo em `exemplos/benchmark.py` e regenerar `benchmark.txt` — ou aceitar como está. Não afeta o relatório |
| A5 | Afirmações técnicas mantidas no relatório (41 testes de contrato × 5 classes = 205; modelo aleatório com 1500 operações; teste de 50 mil nós; benchmark; `alfa`/`tolerancia` do bandejão; cursor invalidado por versão) | Garantir que o texto final é sustentado pelo código | `tests/test_contrato_listas.py`, `exemplos/benchmark.py`, `aplicacoes/bandejao.py`, `estruturas/base.py` | **Validada** nesta auditoria | — |
| A6 | Auditoria funcional do editor de figuras: o editor existia só como biblioteca (uso por chamadas em Python) | O enunciado pede "criar um editor"; sem interface, a demonstração exigia escrever código | `aplicacoes/terminal_figuras.py` (`python -m aplicacoes.terminal_figuras`), `tests/test_terminal_figuras.py`, README ("Editor de figuras pelo terminal"), relatório §5 ("Uso pelo terminal") | **Resolvida**: criada a interface de terminal sobre o `EditorDeFiguras`, testada por sessões completas de comandos | — |
| A7 | Defeitos encontrados na auditoria. **D1:** `EditorDeFiguras.concatena(..., remove_originais=True)` removia as originais antes de verificar o nome novo; se o nome já existisse, a operação falhava e as originais se perdiam. **D2:** `desenha(arquivo)` chamava `matplotlib.use("Agg")`; depois disso, `desenha()` não abria mais a janela na mesma sessão | Perda de dados (D1) e demonstração quebrada (D2) | `aplicacoes/editor_figuras.py`; testes `TesteConcatenacaoAtomica` e `TesteDesenhoEmArquivo` em `tests/test_terminal_figuras.py`, que falham contra a versão anterior do editor e passam na atual. D2 conferido também com a janela real (backend `tkagg` mantido após gravar PNG) | **Resolvida** | As imagens de `docs/figuras/` não foram regeneradas (o desenho em arquivo usa agora `matplotlib.figure.Figure`, com o mesmo resultado visual); regenerar só se necessário |
| A8 | O editor não insere nem remove vértices (só altera, translada e escala); `figura.pontos` é público e, se manipulado diretamente, ignora a validação | O enunciado exige apenas *alterar* pontos; inserir/remover é esperado num editor, mas não é requisito explícito | `aplicacoes/figura.py` | **Pendente (decisão do usuário, opcional)** | Implementar `insere_vertice`/`remove_vertice` com validação (e comandos no terminal) — ou aceitar como está |

## B. Validações documentais

| # | Descrição | Por que verificar | Evidência / arquivo | Situação | Ação para encerrar |
|---|---|---|---|---|---|
| B1 | Figuras 1 e 2 do enunciado | O relatório anterior dizia que as imagens não estavam disponíveis | O PDF do enunciado no repositório do grupo (`T1 - Estruturas de Datos Lineares/T1 - Estruturas Lineares.pdf`, pág. 4) **contém** as duas figuras | **Resolvida**: a afirmação foi retirada do relatório; o texto passou a citar as figuras do enunciado | — |
| B2 | Post-mortem (§10.1): faltavam os prompts reais (só 2 estavam transcritos, sem acentos) | O enunciado exige "os prompts chave utilizados"; prompts não podem ser inventados | `docs/evidencias/log_de_prompts_01.md` (sessão de 24/11) e `log_de_prompts_02.md` (sessão de 06/12, extraído do registro do Claude Code); `docs/gerar_relatorio.py` lê os dois e transcreve literalmente | **Resolvida** (06/12/2026) | Se outro integrante contribuir com prompts para esta implementação, acrescentar um `log_de_prompts_03.md` e uma linha na §10.1 |
| B3 | Conflito: pedido de retirar do relatório o "registro de prompts e uso de IA" × exigência do enunciado | O item 2 de "Resultado a ser Entregue" exige uma seção de post-mortem da IA | Enunciado, pág. 5; relatório §10 | **Resolvida** (decisão do usuário em 06/12/2026: manter a §10 e completá-la com os prompts reais) | — |
| B4 | Código bruto v0 foi **reconstituído** por patch reverso | Transparência da evidência do post-mortem | `docs/evidencias/v0_codigo_bruto_ia/`, `docs/evidencias/diff_v0_para_v1.patch`; relatório §10 | **Resolvida** (declarado no relatório) | — |
| B5 | Datas das atividades em sala | O relatório anterior dizia 17/11 a **08/12**; o enunciado diz 17/11 a **05/12** | Enunciado, pág. 1 | **Resolvida**: a linha foi retirada do relatório (informação administrativa) | — |
| B6 | Nome da disciplina | Enunciado: "Tópicos em Ciência de Dados B: Estruturas de Dados e seus Algoritmos"; notebooks: "Estrutura de Dados" | Folha de rosto | **Resolvida** (decisão do grupo: "Top. Ciência de Dados: Estrutura de Dados") | — |
| B7 | Referência cruzada errada: a observação sobre "del" remetia à "§7" (Testes) | Referência quebrada | Relatório §8 | **Resolvida**: agora remete à observação 5 da mesma seção | — |
| B8 | Texto do code review em primeira pessoa ("que eu julgava") | Linguagem impessoal | Relatório §10.3 | **Resolvida** | — |
| B9 | As imagens do sweep trazem no título interno a expressão "Exemplo complementar de sweep" | Resquício da fase em que a Figura 2 era tida como indisponível; as legendas do relatório já são neutras | `docs/gerar_figuras.py`, `docs/evidencias/exemplo_sweep_alternativo*.png` | **Validada** (mantida: não afeta o conteúdo) | Opcional: retirar a palavra "complementar" do título e regenerar as imagens |
| B10 | O registro `docs/evidencias/demo_editor_figuras.txt` mostra o caminho `/mnt/attach/...` (gerado em outro ambiente) | Evidência deve ser reprodutível nesta máquina | `docs/evidencias/demo_editor_figuras.txt` | **Pendente** (cosmético) | Regenerar com `python -m exemplos.demo_editor_figuras` (grava SVGs em `saida/`, ignorado pelo Git) — ou aceitar como está |

## C. Reprodutibilidade e ambiente

| # | Descrição | Por que verificar | Evidência / arquivo | Situação | Ação para encerrar |
|---|---|---|---|---|---|
| C1 | Suíte em CPython 3.10, 3.11, 3.12, 3.13 e 3.14 no Windows 11 (com matplotlib e reportlab) | Declarar compatibilidade só com execução real | `docs/evidencias/execucao_05_versoes_python_suite_atual.txt` (293 testes; o `execucao_03` registra a suíte anterior, de 278) | **Validada** | — |
| C2 | Linux (Ubuntu) e Windows no CI | Nunca executado fora desta máquina | `.github/workflows/testes.yml`; execução do commit `3490ae6` no GitHub Actions de `RamonBRK/tarefa05-estruturas-lineares` | **Validada** (CI aprovado, conferido pelo usuário em 06/12/2026) | — |
| C3 | CI nunca rodou no GitHub | Não considerar a CI concluída sem a execução | idem | **Validada** (primeira execução aprovada após o push de 06/12/2026) | — |
| C4 | O workflow não roda dentro de uma subpasta: o GitHub só lê `.github/workflows/` na raiz | O projeto entrou como subpasta do repositório do grupo | Branch `t1-hierarquia-classes` de `mateus-ma/trabalhos-ED26`: `.github/workflows/t1-hierarquia-classes.yml` na raiz, com `paths:` restrito à subpasta e `working-directory` | **Pendente (aguarda o PR)** | Conferir a execução do workflow no PR; encerrar após o merge. O `testes.yml` dentro da subpasta fica sem efeito lá (mantido para a subpasta continuar idêntica a este repositório) |
| C5 | Versão-base Python 3.12; dependências separadas | Decisão registrada | `.python-version`, `requirements.txt` (matplotlib), `requirements-dev.txt` (+ reportlab) | **Resolvida** (decisão) | — |
| C6 | PDFs são só ASCII e seriam tratados como texto pelo Git (CRLF corromperia) | Integridade dos PDFs no checkout Windows | `.gitattributes` (`*.pdf binary`, `*.png binary`) | **Resolvida** | — |
| C7 | O comentário do workflow ainda diz "278 testes" | Desatualizado após a interface de terminal (o CI em si não depende do número) | `.github/workflows/testes.yml`, linha 11 | **Pendente** (cosmético) | Atualizar o comentário para 293 junto com C2/C3/C4 (a configuração de CI não foi alterada nesta etapa) |

## D. Entrega e integração

| # | Descrição | Por que verificar | Evidência / arquivo | Situação | Ação para encerrar |
|---|---|---|---|---|---|
| D1 | Folha de rosto independente, com os dados definitivos (4 integrantes, DRE, link do repositório) | Cada integrante posta a sua no AVA | `docs/folha_rosto.pdf` | **Validada** (inalterada nesta revisão) | — |
| D2 | Três PDFs consistentes: `folha_rosto.pdf` (1 pág.), `relatorio.pdf` (9 pág.), `relatorio_completo.pdf` (10 pág.) | Texto do relatório idêntico nos dois arquivos, sem folha de rosto duplicada | `docs/*.pdf`, regenerados com a §10.1 completa | **Validada** | Regenerar se o texto mudar |
| D3 | Integração no repositório do grupo `mateus-ma/trabalhos-ED26`, pasta `T1 - Estruturas de Datos Lineares/` | O enunciado exige o link e o relatório no repositório | Branch `t1-hierarquia-classes` enviado em 06/12/2026: `git subtree add` com o histórico completo em `T1 - Estruturas de Datos Lineares/hierarquia-classes/` (commit `74bd353`) + workflow na raiz. Só acrescenta arquivos; nada do grupo foi alterado | **Pendente (PR)** | Abrir o PR em https://github.com/mateus-ma/trabalhos-ED26/pull/new/t1-hierarquia-classes, revisão do grupo e merge. Atualizações futuras: `git subtree pull --prefix="T1 - Estruturas de Datos Lineares/hierarquia-classes" <este repositório> main` |
| D4 | Postagem no AVA | Exigência da entrega | — | **Pendente** | Cada integrante posta `folha_rosto.pdf`; apenas um posta `relatorio_completo.pdf` |
| D5 | Plano B por e-mail | Indisponibilidade do AVA no prazo | milton@matematica.ufrj.br | **Pendente** (só se necessário) | Enviar PDF + link dentro do prazo |
| D6 | Commits desta revisão | Rastreabilidade incremental | `638fd75` (correções D1/D2, interface de terminal, testes) e `3490ae6` (relatório, PDFs, evidências 04/05, README, checklist, este documento), enviados ao `origin` | **Resolvida** | — |
| D7 | `CLAUDE.md` não versionado | Ajuda na rastreabilidade do uso de IA, mas registra instruções internas | `CLAUDE.md` | **Pendente (decisão do usuário)** | Decidir se entra no repositório |
| D8 | Histórico do Git começa em `ad57d70` (projeto inteiro) | O enunciado pede histórico rastreável | `git log` | **Resolvida** (decisão: não reescrever o histórico; seguem-se commits incrementais) | — |
| D9 | `docs/figuras/sweep_antes.png` e `sweep_depois.png` não aparecem mais no relatório | Arquivos sem uso no relatório | `docs/figuras/`, `docs/gerar_figuras.py` | **Resolvida** (decisão: mantidos; continuam sendo gerados) | — |
| D10 | O branch `desenvolvimento-t1` do repositório do grupo (usuário `Gazadolez`, 06/12/2026) tem **outra implementação completa da T1** (`etapa03/` a `etapa06/`, interface Streamlit, pytest, `log_prompts.md`, `auditoria.md`), ainda fora da `main` | Duas entregas da mesma tarefa; o relatório e a folha de rosto precisam corresponder ao que o grupo entregar | `origin/desenvolvimento-t1` em `mateus-ma/trabalhos-ED26` | **Pendente (decisão do grupo)** | Decidir qual implementação é a entrega (ou se as duas ficam, em subpastas separadas). A integração deste projeto foi feita em subpasta própria para não conflitar com as etapas do colega |
