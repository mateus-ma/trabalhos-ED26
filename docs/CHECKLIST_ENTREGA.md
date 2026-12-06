# Checklist — "Resultado a ser Entregue" e requisitos do enunciado

## A. Produtos da entrega

Prazo (confirmado pelo grupo; não consta no enunciado): **06/12/2026, 23h59**.

| # | Item exigido | Situação | Onde / o que falta |
|---|---|---|---|
| 1 | Link do repositório (GitHub Classroom / GitLab) | **PENDENTE (grupo)** | Repositório do grupo: https://github.com/mateus-ma/trabalhos-ED26 (link já está na folha de rosto). O código desta tarefa **ainda não foi enviado** para lá: integrar na pasta `T1 - Estruturas de Datos Lineares/` (que contém o enunciado da Tarefa 05) e dar push |
| 2 | Relatório de Análise Crítica em PDF (estruturas, módulos, rotinas, complexidades, problemas, conclusão) | **Gerado (revisão editorial feita), aguardando 2b** | `docs/relatorio.pdf` (sem folha de rosto) e `docs/relatorio_completo.pdf` (com), gerados por `docs/gerar_relatorio.py`. Pendências internas em `docs/PENDENCIAS_VALIDACAO.md` |
| 2b | Seção de post-mortem de IA: log de prompts + código bruto | **PENDENTE (grupo)** | §10.1 tem só os 2 prompts cujo texto está disponível; o grupo deve acrescentar os prompts que de fato usou (não inventar). Código bruto: `docs/evidencias/v0_codigo_bruto_ia/` (reconstituído por patch reverso, declarado na §10). Ver B2/B3 em `docs/PENDENCIAS_VALIDACAO.md` |
| 2c | Code review do código gerado pela IA | Pronto (sujeito à revisão do grupo) | relatório §9.3 |
| 2d | Justificativa de refatoração | Pronto | relatório §9.4, `docs/evidencias/diff_v0_para_v1.patch` |
| 2e | Evidência de testes (código refatorado melhora o gerado) | Pronto | relatório §9.5, `docs/evidencias/execucao_*.txt` |
| 3 | Folha de rosto: nomes completos + DRE + link do GitHub | Pronto | `docs/folha_rosto.pdf` (documento independente, 1 página). **Cada integrante posta a folha de rosto; só UM posta o relatório completo** |
| 4 | Relatório postado no AVA **e** no repositório | **PENDENTE (grupo)** | PDFs gerados em `docs/`; falta o push para o repositório do grupo e a postagem no AVA@UFRJ |
| 5 | Plano B: e-mail com PDF + link dentro do prazo | Informativo | milton@matematica.ufrj.br, até 06/12/2026 23h59 |
| — | Histórico de commits rastreável (uso de IA) | **PENDENTE (grupo)** | O repositório começa com um único commit (`ad57d70`, 60 arquivos) com o projeto já refatorado; esse histórico **não** foi reescrito (declarado na §9). As alterações seguintes devem ir em commits incrementais. A evolução v0 → v1 está documentada em `docs/evidencias/` |
| — | CI (GitHub Actions) | Pronto (aprovado no GitHub) | `.github/workflows/testes.yml` (movido de `docs/testes.yml`): Ubuntu 3.10–3.14 + Windows 3.12, falha se houver teste pulado, gera os PDFs. Execução do commit `3490ae6` aprovada em `RamonBRK/tarefa05-estruturas-lineares` (C2/C3). Se o projeto entrar como subpasta do repositório do grupo, o workflow precisa ir para a raiz dele e usar `working-directory` |
| — | Figuras 1 e 2 do enunciado (concatenação e sweep) | Validado | O PDF do enunciado no repositório do grupo contém as figuras. Sweep validado pelo usuário; concatenação conferida com a Figura 1 (A1/A2/B1 em `docs/PENDENCIAS_VALIDACAO.md`) |
| — | Ambiente reproduzível | Pronto | `requirements.txt` (matplotlib), `requirements-dev.txt` (+ reportlab), `.python-version` (3.12), instruções no README. Suíte: **293 testes, 0 falhas, 0 pulados** em 3.10, 3.11, 3.12, 3.13 e 3.14 (`docs/evidencias/execucao_05_versoes_python_suite_atual.txt`). Sem matplotlib, 4 testes são pulados |

## B. Requisitos de programação (classe abstrata `EstruturaLinear` + subclasses)

| Enunciado | Método(s) | Testes |
|---|---|---|
| 1. comprimento | `comprimento()`, `__len__` | `test_vazia` |
| 2. vazia (underflow) / cheia (overflow) | `esta_vazia()`, `esta_cheia()`, `capacidade=`; `EstruturaVaziaError`, `EstruturaCheiaError` | `test_overflow`, `test_underflow`, `test_estende_e_atomico_no_overflow` |
| 3. criar a partir de iterators | `Classe(iteravel)`, `Classe.de_iteravel(...)`, `estende()` | `test_constroi_de_iterator_e_de_iteravel` |
| 4a/4b. inserir início/fim | `insere_no_inicio`, `insere_no_fim` | `test_insere_inicio_fim` |
| 4c. inserir na posição i (exceção out of bound) | `insere_na_posicao` | `test_insere_na_posicao*` |
| 4d. inserir antes/depois da chave k (exceção ou fim) | `insere_antes_da_chave`, `insere_depois_da_chave` (`se_ausente="erro"/"fim"`) | `test_insere_antes_depois_da_chave`, `test_insere_chave_ausente` |
| 5a/5b. atualizar chave k / posição i | `atualiza_chave`, `atualiza_posicao` | `test_atualiza_*` |
| 6a–6d. remover início/fim/posição/chave (exceção ou nada) | `remove_do_inicio/_do_fim/_na_posicao/_chave` (`se_ausente="erro"/"ignora"`) | `test_remove_*` |
| 7 "recuperar" (remove e devolve) | `recupera_do_inicio/_do_fim/_da_posicao/_chave` | `test_remove_inicio_fim` |
| 7a–7c. consultar início/fim/posição | `consulta_inicio`, `consulta_fim`, `consulta_posicao` | `test_consultas_por_posicao` |
| 7d. consultar chave k (1ª ocorrência; exceção ou nada) | `consulta_chave` (`se_ausente="erro"/"none"`) | `test_consulta_chave` |
| 7e. próximo item de chave k | `consulta_proxima`, `ocorrencias()` | `test_consulta_proxima*`, `test_ocorrencias_iterador` |
| Operador `[]` e interface iterator | `__getitem__/__setitem__/__delitem__`, `__iter__`, `__reversed__`, `__contains__` | `test_indexacao_iteracao_contem` |
| swap de posições sucessivas + ordenação por troca | `troca(i)`, `ordena()` (bolha) | `test_troca`, `test_ordena*`, `test_modelo_aleatorio` |
| Lista simples: concatenação | `concatena` | `test_concatena*` |
| Lista simples: separação por chave/posição | `separa_na_chave`, `separa_na_posicao` | `test_separa_*` |
| Lista simples: inserir lista L1 entre nós de L2 | `insere_lista_na_posicao`, `insere_lista_antes/depois_da_chave` | `test_insere_lista_*` |
| Lista dupla | `ListaEncadeadaDupla` (mesma API, `ant`) | mesmo contrato |
| Lista circular dupla | `ListaCircularDupla` | `test_circular_fecha_o_anel` |
| Fila simples (FIFO) / Fila dupla (deque) | `Fila` (`enfileira/desenfileira`), `Deque` | `test_fila_fifo`, `test_deque_quatro_extremidades` |

## C. Problemas aplicados

| Problema | Módulo | Testes |
|---|---|---|
| Lista invertida (lista de listas simples; (linha, posição)) | `aplicacoes/lista_invertida.py` | `tests/test_lista_invertida.py` |
| Editor de figuras: gerir lista, arquivo .txt/.csv, perímetro, translação, escala, concatenação, sweep, desenho | `aplicacoes/figura.py`, `editor_figuras.py` | `tests/test_figuras.py`, `tests/test_terminal_figuras.py` |
| Editor de figuras utilizável sem escrever código (interface de terminal) | `aplicacoes/terminal_figuras.py` (`python -m aplicacoes.terminal_figuras`) | `tests/test_terminal_figuras.py` (sessões completas de comandos) |
| Fila do bandejão: previsão, contador regressivo, desistência, atraso/adiantamento, não comparecimento | `aplicacoes/bandejao.py` | `tests/test_bandejao.py` |
