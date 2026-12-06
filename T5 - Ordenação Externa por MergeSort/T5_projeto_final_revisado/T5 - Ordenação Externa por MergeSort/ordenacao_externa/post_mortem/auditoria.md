# Auditoria V1 → V2

| Item do PDF | Evidência V2 |
|---|---|
| 1 | CSV sintético de 5.400.394 bytes, orçamento estimado de 1.048.576 bytes |
| 2 | DRE inteiro único, gerador com semente fixa |
| 3 | external_merge_sort(source,column,order); CLI main.py |
| 4 | divide(lo,hi) recursivo com caso base de um run |
| 5a | buffer por estimativa de tamanho; flush antes de exceder |
| 5b | list.sort estável |
| 5c | run_path e csv.writer |
| 5d | merge de dois arquivos, leitura sequencial, 43 runs e 42 merges |
| 5e | unlink e TemporaryDirectory; testes de limpeza |
| Entrega | relatório, folha de rosto e publicação ainda pendentes |

## Revisão
- V1 aceita cabeçalhos duplicados, NaN isolado e CSV com aspas não fechadas. V2 rejeita; ver regressoes.txt.
- V1 abre saída diretamente, truncando conteúdo anterior se houver erro de escrita. V2 usa arquivo de estágio no mesmo diretório e os.replace; regressão com falha injetada comprova preservação. Não é garantia de durabilidade após perda de energia.
- V1 mantém lista de R caminhos. V2 deriva caminhos por índices, reduz metadados de O(R) para O(log R) na pilha recursiva. Não elimina arquivos em disco.
- V1 reconverte as duas chaves em cada comparação; V2 guarda chaves correntes. Não se demonstrou ganho de tempo consistente.
- V2 rejeita hardlinks de entrada/saída e tipos inválidos; CLI captura csv.Error.
- O orçamento continua estimado: não limita RSS, parser, registros correntes, overhead do interpretador ou buffers de I/O. Um registro maior que o orçamento é rejeitado após leitura. Gerador e validação integral não estão sujeitos ao orçamento da ordenação.

## Complexidade
N registros, B registros por run (aproximadamente), R runs. Ordenação interna O(N log B), merge O(N log R), I/O O(N(1+log R)) registros, disco temporário O(tamanho do CSV), memória de trabalho estimada O(B) registros mais O(log R) caminhos/pilha e registros correntes. Tamanhos variáveis de registros e custo de comparação devem ser considerados. V1 tem adicional O(R) caminhos.

## Evidências
15 testes V2 em testes_v2.txt. benchmark.json contém uma execução por versão e sentido, processos separados, tempo perf_counter e pico RSS Linux ru_maxrss antes da validação integral. RSS inclui ambiente e interpretador, pode herdar pico do processo lançador; não é memória incremental do algoritmo. A primeira tentativa de três repetições excedeu o timeout; reduzimos para uma. Não há base para afirmar ganho estatístico de desempenho. Hashes e comparação integral confirmam igualdade dos resultados em cada sentido. regressoes.txt documenta casos reais e falha de escrita simulada. Nenhuma edição humana comprovada.
