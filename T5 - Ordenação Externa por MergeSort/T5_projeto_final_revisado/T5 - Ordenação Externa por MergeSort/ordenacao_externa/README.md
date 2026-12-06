# Tarefa 05 — Ordenação externa por MergeSort
Python 3.9+; sem dependências externas. CSV com cabeçalho, vírgula e UTF-8.

```sh
python generate_dataset.py
python main.py data/dataset.csv --column DRE --order asc --output data/ordenado.csv
python main.py data/dataset.csv --index 0 --order desc --output data/desc.csv
python -m unittest discover -s tests -v
```

Use `--buffer-bytes` para alterar o orçamento estimado dos registros de cada run. `--key-type` aceita int, decimal e text. O índice começa em zero. O algoritmo divide recursivamente o intervalo de runs e intercala pares por leitura sequencial; empates favorecem o run esquerdo. Temporários são removidos ao concluir ou ocorrer exceção. O orçamento não limita toda a memória do interpretador. O gerador não faz parte da ordenação e mantém os identificadores em RAM.

Versão inicial preservada; consulte a seção da versão 2 abaixo. Consulte post_mortem/ para os códigos brutos e o prompt.

## Versão 2 — auditoria e testes
Consulte `post_mortem/auditoria.md`, `regressoes.txt`, `testes_v2.txt` e `benchmark.json`. Para reproduzir, execute `python post_mortem/regressoes.py` e, no Linux, `python post_mortem/benchmark.py`. O benchmark valida todos os registros após medir a ordenação. O relatório PDF e a folha de rosto estão em `docs/`. O link do repositório deve ser preenchido antes da entrega.

## Entrega
- `docs/relatorio.pdf`: relatório completo.
- `docs/folha_de_rosto.pdf`: folha de rosto individual.
- Preencher o link real do repositório nos dois PDFs antes de publicar e entregar.
- `post_mortem/testes_entrega.txt`: nova execução da suíte na preparação do pacote.
