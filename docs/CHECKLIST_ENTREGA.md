# Checklist — "Resultado a ser Entregue" e requisitos do enunciado

## A. Produtos da entrega

| # | Item exigido | Situação | Onde / o que falta |
|---|---|---|---|
| 1 | Link do repositório (GitHub Classroom / GitLab) | **PENDENTE (grupo)** | Criar o repositório remoto, dar `git push` e colar o link no relatório (`docs/gerar_relatorio.py`, variável `LINK_REPOSITORIO`) |
| 2 | Relatório de Análise Crítica em PDF (estruturas, módulos, rotinas, complexidades, problemas, conclusão) | Pronto | `docs/relatorio.pdf` (gerado por `docs/gerar_relatorio.py`) |
| 2b | Seção de post-mortem de IA: log de prompts + código bruto | Pronto (ver ressalva no relatório, seção 9) | `docs/relatorio.pdf` §9.1–9.2, `docs/evidencias/v0_codigo_bruto_ia/` |
| 2c | Code review do código gerado pela IA | Pronto | relatório §9.3 |
| 2d | Justificativa de refatoração | Pronto | relatório §9.4, `docs/evidencias/diff_v0_para_v1.patch` |
| 2e | Evidência de testes (código refatorado melhora o gerado) | Pronto | relatório §9.5, `docs/evidencias/execucao_*.txt` |
| 3 | Folha de rosto: nomes completos + DRE + link do GitHub | **PENDENTE (grupo)** | Preencher `INTEGRANTES` em `docs/gerar_relatorio.py` e regenerar. Cada integrante posta a folha de rosto (página 1); só UM posta o relatório completo |
| 4 | Relatório postado no AVA **e** no repositório | Metade pronta | PDF já está em `docs/relatorio.pdf`; falta a postagem no AVA@UFRJ |
| 5 | Plano B: e-mail com PDF + link dentro do prazo | Informativo | milton@matematica.ufrj.br (o prazo não consta no enunciado — confirmar) |
| — | Histórico de commits rastreável (uso de IA) | **PENDENTE (grupo)** | Commitar de forma incremental daqui em diante; o histórico anterior à entrega não existe no repositório |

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
| Editor de figuras: gerir lista, arquivo .txt/.csv, perímetro, translação, escala, concatenação, sweep, desenho | `aplicacoes/figura.py`, `editor_figuras.py` | `tests/test_figuras.py` |
| Fila do bandejão: previsão, contador regressivo, desistência, atraso/adiantamento, não comparecimento | `aplicacoes/bandejao.py` | `tests/test_bandejao.py` |
