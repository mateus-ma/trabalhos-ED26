# Tarefa 05 — Hierarquia de Classes de Estruturas de Dados Lineares

MAE014 · UFRJ · Prof. Milton R. Ramirez. Implementação em Python (testada em 3.12 e 3.13; núcleo só usa a biblioteca padrão).

## Estrutura do repositório

```
estruturas/            hierarquia de classes (o "produto" principal)
  excecoes.py            exceções de domínio (underflow, overflow, out of bound, chave ausente)
  base.py                EstruturaLinear  (classe ABSTRATA: API comum a todas)
  listas.py              ListaEncadeada (abstrata) -> Simples, Dupla -> CircularDupla
  filas.py               Fila (sobre a Simples) e Deque (sobre a Dupla)
aplicacoes/            os três problemas do enunciado
  lista_invertida.py     índice de palavras: lista (simples) de listas (simples)
  geometria.py, figura.py, editor_figuras.py   editor de figuras planas
  bandejao.py            problema da fila do bandejão
tests/                 278 testes (unittest, sem dependências)
exemplos/              demos executáveis + benchmark
dados/                 texto e figuras de exemplo (.txt / .csv)
legado/                notebooks do professor + cópia fiel do código-base (objeto de estudo)
docs/                  relatório (gerador do PDF), evidências do post-mortem, figuras
```

### Hierarquia

```
EstruturaLinear (ABC)
 └─ ListaEncadeada (ABC)
     ├─ ListaEncadeadaSimples ── Fila
     └─ ListaEncadeadaDupla ──┬─ Deque
                              └─ ListaCircularDupla   (figuras fechadas)
```

## Como usar

```bash
python -m unittest discover -s tests -t . -v        # roda os 278 testes
python -m exemplos.demo_lista_invertida
python -m exemplos.demo_editor_figuras              # grava SVGs em ./saida/
python -m exemplos.demo_bandejao
python -m exemplos.benchmark
pip install reportlab matplotlib                    # só para o relatório/figuras
python -m docs.gerar_figuras && python -m docs.gerar_relatorio
```

No VS Code: abrir a pasta, selecionar o interpretador Python e usar o *Testing* (unittest, diretório `tests`, padrão `test_*.py`).

```python
from estruturas import ListaEncadeadaSimples, ListaEncadeadaDupla, Fila, Deque

l = ListaEncadeadaSimples([10, 20, 30])        # construtor aceita qualquer iterável/iterator
l.insere_na_posicao(1, 15)                     # posições 0-based; fora do intervalo -> PosicaoInvalidaError
l.insere_depois_da_chave(20, 25)               # chave ausente -> ChaveNaoEncontradaError (ou se_ausente="fim")
l.ordena()                                     # bolha, usando troca() de posições sucessivas
resto = l.separa_na_posicao(2)                 # slices; l.concatena(resto) desfaz
```

## Convenções importantes

* Posições **0-based** (o código-base do professor era 1-based; ver relatório).
* "Chave" de um item = `item.chave` se existir, senão o próprio item; ou `chave=callable` no construtor.
* Comportamentos alternativos do enunciado ("lançar exceção **ou** não fazer nada/inserir no fim") são
  escolhidos por `se_ausente=`: `"erro"`, `"fim"`, `"ignora"`, `"none"`.
* "Consultar" devolve **referência** ao item (não cópia); "recuperar" (`recupera_*`/`remove_*`) retira e devolve.
* `concatena`/`insere_lista_*` **movem** os nós da outra lista (O(1)); use `copiar=True` para preservá-la.

## Cobertura do enunciado

Ver [`docs/CHECKLIST_ENTREGA.md`](docs/CHECKLIST_ENTREGA.md) (requisito → método → teste) e o relatório em
`docs/relatorio.pdf`.
