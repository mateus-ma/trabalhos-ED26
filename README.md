# Tarefa 05 — Hierarquia de Classes de Estruturas de Dados Lineares

MAE014 (Top. Ciência de Dados: Estrutura de Dados) · UFRJ · 2026.2 · Prof. Milton R. Ramirez.
Implementação em Python; o núcleo (`estruturas/`, `aplicacoes/`) só usa a biblioteca padrão.

**Versão recomendada: Python 3.12** (`.python-version`). A suíte completa (278 testes, 0 falhas, 0 pulados) foi
executada com sucesso em CPython **3.10, 3.11, 3.12, 3.13 e 3.14** no Windows 11
(`docs/evidencias/execucao_03_versoes_python.txt`).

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
tests/                 278 testes (unittest; 1 deles exige matplotlib)
exemplos/              demos executáveis + benchmark
dados/                 texto e figuras de exemplo (.txt / .csv)
legado/                notebooks do professor + cópia fiel do código-base (objeto de estudo)
docs/                  gerador e PDFs da entrega, evidências do post-mortem, figuras
  folha_rosto.pdf        só a folha de rosto (cada integrante posta a sua no AVA)
  relatorio.pdf          só o relatório, sem folha de rosto
  relatorio_completo.pdf folha de rosto + relatório
.github/workflows/     CI (GitHub Actions): suíte em 3.10–3.14 + geração dos PDFs
requirements.txt       dependência de uso (matplotlib)
requirements-dev.txt   requirements.txt + reportlab (suíte completa e PDFs)
```

### Hierarquia

```
EstruturaLinear (ABC)
 └─ ListaEncadeada (ABC)
     ├─ ListaEncadeadaSimples ── Fila
     └─ ListaEncadeadaDupla ──┬─ Deque
                              └─ ListaCircularDupla   (figuras fechadas)
```

## Ambiente

| Arquivo | Conteúdo | Para quê |
|---|---|---|
| `requirements.txt` | `matplotlib` | desenhar figuras (`EditorDeFiguras.desenha`, `docs/gerar_figuras.py`) e o teste `test_desenha_com_matplotlib` |
| `requirements-dev.txt` | `requirements.txt` + `reportlab` | rodar a suíte completa e gerar os PDFs |

Sem o matplotlib, 277 testes passam e 1 é **pulado**. Com `requirements-dev.txt` instalado, os 278 rodam.

### Windows (PowerShell)

```powershell
py install 3.12                      # só se ainda não tiver o 3.12 (Python Install Manager)
py -V:3.12 -m venv .venv             # em instalações antigas do launcher: py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1           # se bloquear: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

(Sem ativar o ambiente, use `.venv\Scripts\python.exe` no lugar de `python` nos comandos abaixo.)

### Linux / macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

## Como usar

```bash
python -m unittest discover -s tests -t . -v        # suíte completa: 278 testes, nenhum pulado
python -m exemplos.demo_lista_invertida
python -m exemplos.demo_editor_figuras              # grava SVGs em ./saida/
python -m exemplos.demo_bandejao
python -m exemplos.benchmark
python -m docs.gerar_figuras                        # figuras do relatório (docs/figuras/ e exemplo do sweep em docs/evidencias/)
python -m docs.gerar_relatorio                      # gera os três PDFs em docs/
```

No VS Code: abrir a pasta, selecionar o interpretador `.venv` e usar o *Testing* (unittest, diretório `tests`, padrão `test_*.py`).

O workflow `.github/workflows/testes.yml` roda a suíte a cada push/PR (Ubuntu: 3.10–3.14; Windows: 3.12), falha se
algum teste for pulado e gera os PDFs.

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

Ver [`docs/CHECKLIST_ENTREGA.md`](docs/CHECKLIST_ENTREGA.md) (requisito → método → teste, e o que falta para a entrega)
e o relatório em `docs/relatorio.pdf`.
