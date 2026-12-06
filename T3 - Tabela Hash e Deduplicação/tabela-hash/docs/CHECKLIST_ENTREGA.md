# Checklist da entrega — Tarefa 07 (T3)

Requisito do enunciado → onde está → como é verificado. Situação dos passos: `python -m entrega`.

| # | Requisito | Implementação | Verificação |
|---|---|---|---|
| 1 | Tabela hash sobre estrutura linear indexável, entradas do tipo do objeto | `hashing/base.py` (`TabelaHash`, `Entrada`), armazenamento em `list` | `tests/test_tabelas_contrato.py` |
| 2 | Chave de busca escolhida pelo grupo | DRE (experimentos); registro normalizado ou colunas (deduplicação) | `test_tipos_de_chave`, `test_sem_normalizar_e_por_colunas` |
| 3 | Função hash intercambiável; testar os 7 tipos | `hashing/funcoes.py` (`por_nome`) | `tests/test_funcoes.py`; E1 (42 combinações); `test_modelo_aleatorio_contra_dict` com as 7 |
| 4 | Endereçamento aberto | `hashing/enderecamento_aberto.py` (linear, quadrática, duplo) | contrato (`TesteLinear`, `TesteQuadratica`, `TesteDuplo`) |
| 5 | Encadeamento exterior | `hashing/encadeamento.py` (`TabelaEncadeamentoExterior`) | `TesteExterior` |
| 6 | Encadeamento interior | `hashing/encadeamento.py` (`TabelaEncadeamentoInterior`) | `TesteInterior` |
| 7 | Baldes | `hashing/baldes.py` | `TesteBaldes` |
| 8 | Inserir(chave, dado), buscar, remover pela chave | `insere`, `busca`, `remove` (+ `in`, `[]`, `del`) | `test_insere_busca_remove`, `test_chave_ausente` |
| 9 | Deduplicação de CSV em O(n) | `aplicacoes/deduplicacao.py` | `tests/test_deduplicacao.py`; E5 confere com o gabarito |
| 10 | Duplicatas resolvidas na rotina de colisão | `_trata_igual` em `hashing/base.py` | `test_chave_repetida_politicas`, `test_ao_duplicar_recebe_a_entrada_existente` |
| 11 | Comparação com ordenação O(n log n) | `merge_sort`, `deduplica_por_ordenacao` | `test_ordenacao_e_hash_produzem_o_mesmo_resultado`; E4 |
| 12 | Quando atualizar a função hash | `PoliticaRehash`, `_depois_de_inserir`, `renovada()` | `test_funcao_ruim_e_trocada_pela_politica`; E3 |
| 13 | Relatório com post-mortem de IA (prompts, código bruto, revisão, refatoração, testes) | `docs/gerar_relatorio.py` §10; `docs/evidencias/` | passo `verificacao` |
| 14 | Folha de rosto (nomes, DRE, link do GitHub) | `docs/folha_rosto.pdf` | passo `verificacao` (1 página) + revisão humana |
| 15 | Link do repositório; postagem no AVA e no repositório; plano B por e-mail | — | passos `publicacao` e `ava` (manuais) |
