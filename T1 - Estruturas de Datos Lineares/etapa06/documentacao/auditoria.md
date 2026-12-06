# Auditoria da etapa 06
Fonte: Tarefa 05 – Hierarquia de Classes de Estruturas de Dados Lineares, Milton R Ramirez, 12/11/2026, páginas 1–6. Base: etapa05.zip. Revisão assistida por IA, ainda sujeita à revisão humana.

| Requisito | Implementação | Situação |
|---|---|---|
| Classe abstrata e quatro subclasses | estruturas/estrutura_linear.py, lista_simples.py, lista_dupla.py, queue.py, deque.py | Implementado |
| Comprimento, vazio, cheio, iteráveis | tamanho, esta_vazia, esta_cheia, carregar e construtores | Implementado |
| Inserção início/fim/índice/antes/depois | EstruturaLinear e listas | Implementado |
| Atualização e remoção por índice/chave | atualizar, atualizar_chave, remover, remover_chave | Implementado |
| Consulta extremos/índice/chave e próximo | consultar, buscar, buscar_proximo | Implementado |
| Indexação, iteração, swap e ordenação | __getitem__, __setitem__, __iter__, swap, ordenar | Implementado |
| Lista simples por referências, concatenação, separação, inserção de lista | ListaSimples | Implementado; transferência destrutiva documentada |
| Índice TXT lista de listas | IndiceInvertido e indice_ui | Implementado; consulta linear no vocabulário |
| Figuras abertas/fechadas e circularidade | Figura, ListaDupla | Implementado |
| Criar, editar, desenhar, remover, importar TXT/CSV | interface_geometrica.py, ler_figuras | Código implementado; interface a validar |
| Perímetro, edição individual, subsequência e total, translação e escala | Figura | Implementado; escala na origem |
| Concatenação e sweep | Figura.concatenar, Figura.sweep | Implementado para resultados simples sem cruzamentos; interface a validar |
| FIFO e deque | Queue, Deque | Implementado; métodos gerais herdados permanecem públicos por exigência da classe abstrata |
| Estimativa prévia, contador, cancelamento, atraso/adiantamento, ausência | Bandejao e interface_bandejao.py | Lógica implementada; atualização visual a validar |
| Relatório PDF, capa, link, AVA | etapa 07 | Pendente |

## Evidências e revisão
31 testes originais passaram. Com nove casos novos: 8 falhas, 32 aprovados. Após correções: 40 aprovados. Os logs integrais estão em testes_antes.txt e testes_depois.txt. A ausência de Streamlit no ambiente impede teste da interface real; compileall verifica somente sintaxe. Não afirmar revisão manual pelo aluno até que ocorra.

## Complexidade
Listas: espaço O(n), acesso por índice e chave O(n), inserção e remoção inicial O(1), inserção final O(1), remoção final simples O(n) e dupla O(1). Concatenação simples O(1), separação e inserção de cadeia O(n) no pior caso. Bubble sort concreto O(n²) pior caso, O(n) melhor caso, espaço auxiliar O(1). Índice invertido: N palavras totais, V distintas, construção O(NV), consulta O(V+k) incluindo exibição de k ocorrências, espaço O(N+V). Geometria: validação O(n²) tempo, O(n) espaço auxiliar; perímetro O(n); concatenação O((n+m)²); sweep com t pontos O((n+2t)²). Bandejão: entrada, entrega, ausência e previsão O(1), cancelamento e tabela O(n), espaço O(n). Interface pode reconstruir índice a cada rerun. Simulação por sessão, sem persistência ou multiusuário.
