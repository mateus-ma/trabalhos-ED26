# Tarefa 07 — Tabela de Hashing

MAE014 (Top. Ciência de Dados: Estrutura de Dados) · UFRJ · 2026.2 · Prof. Milton R. Ramirez.
No repositório do grupo é a pasta "T3 - Tabela Hash e Deduplicação".

O projeto é em Python, e o núcleo (`hashing/`, `aplicacoes/`, `dados/`) usa só a biblioteca padrão.

## Por onde começar

```
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -r requirements-dev.txt
python -m entrega                 # mostra em que passo a entrega está e qual é o próximo
python -m entrega continuar       # executa os passos automáticos pendentes ou desatualizados
```

`python -m entrega` é o roteiro da entrega. Os passos são: ambiente, dataset, testes, experimentos, figuras,
post-mortem, prompts, relatório, verificação, revisão, git, publicação e AVA.

- O estado fica em `entrega/estado.json`. Cada passo guarda uma impressão digital dos arquivos de que depende.
- Se algum desses arquivos mudar, o passo aparece como desatualizado e é refeito na próxima execução.
- Passos manuais (revisão, publicação e AVA) se confirmam com `python -m entrega marcar <passo> "nota"`.
- O roteiro nunca faz commit, push ou PR.

## Estrutura

```
hashing/               a tabela de hashing (o "produto" principal)
  chaves.py              chave -> inteiro, determinístico (não usa hash() do Python)
  funcoes.py             7 funções: divisão, multiplicação, dobra, meio-quadrado, extração, raiz, universal
  base.py                TabelaHash (ABC): API, estatísticas, duplicatas, redimensionamento, troca de função
  enderecamento_aberto.py  sondagem linear, quadrática e duplo hash
  encadeamento.py        encadeamento exterior e interior (coalescido)
  baldes.py              baldes (buckets)
aplicacoes/deduplicacao.py   deduplicação de CSV em O(n) + solução por ordenação (merge sort)
dados/                 dataset sintético de alunos (gerar_dataset.py, alunos.csv, gabarito)
experimentos/          E1..E5 e figuras: python -m experimentos [e1 e2 e3 e4 e5 figuras]
tests/                 suíte unittest
entrega/               roteiro da entrega (python -m entrega)
docs/                  gerador do relatório, PDFs, figuras e evidências do post-mortem
```

## Uso

```python
from hashing import cria_tabela, por_nome, PoliticaRehash

t = cria_tabela("exterior", capacidade=1000, funcao=por_nome("universal", semente=1),
                politica=PoliticaRehash(custo_max=8))
t.insere(123224894, "Mateus")
t.insere(123224894, "outro", se_existir="ignora")   # False: duplicata = colisão com chave igual
t.busca(123224894)        # "Mateus"
t.remove(123224894)
```

| Item | Opções |
|---|---|
| Métodos (`cria_tabela`) | `linear`, `quadratica`, `duplo`, `exterior`, `interior`, `baldes` |
| Funções (`por_nome`) | `divisao`, `multiplicacao`, `dobra`, `meio_quadrado`, `extracao`, `raiz`, `universal` |

Deduplicação pela linha de comando:

```
python -m aplicacoes.deduplicacao dados/alunos.csv saida/alunos_sem_duplicatas.csv
python -m aplicacoes.deduplicacao dados/alunos.csv saida.csv --colunas dre --metodo linear --funcao divisao
```

## Testes

```
python -m unittest discover -s tests -t . -v
```

## Entregáveis

- `docs/folha_rosto.pdf`, `docs/relatorio.pdf` e `docs/relatorio_completo.pdf`, gerados por `python -m docs.gerar_relatorio`.
- O post-mortem de IA fica em `docs/evidencias/`:
  - `v0_codigo_bruto_ia/`: o código bruto gerado pela IA, antes de qualquer teste;
  - `execucao_01_testes_contra_v0.txt`: a execução dos testes contra o v0;
  - `diff_v0_para_final.patch`: a diferença entre o v0 e o código final;
  - `log_de_prompts_NN.md`: os prompts, com o texto literal.
