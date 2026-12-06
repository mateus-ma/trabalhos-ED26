# T1 — Estruturas lineares (etapa 03)
No terminal do Codespaces, dentro desta pasta:

```bash
python -m pip install -r requirements.txt
python -m pytest -v
python -m streamlit run app.py --server.address 0.0.0.0
```
Abra a porta 8501 na aba Ports. A interface atual cobre o índice invertido; as demais aplicações serão adicionadas nas próximas etapas.

## Etapa 04
Menu lateral: índice invertido e editor geométrico. Coordenadas x,y por linha; blocos separados por linha vazia. Índices de vértices começam em zero. Escala em relação à origem. Sweep usa deslocamentos relativos ao primeiro ponto da trajetória. Concatenação cria nova figura, preservando originais. Figuras ficam na sessão, sem persistência em disco.

## Etapa 05
Menu Fila do bandejão: entrada, senha, cancelamento, previsão e atualização a cada segundo, entrega simulada com desvio e ausência. Tempo médio fixo de 3 minutos, primeira retirada após um intervalo. Simulação por sessão, não é um serviço multiusuário persistente. Queue e Deque herdam ListaDupla e suas operações gerais; a aplicação usa a interface FIFO, exceto cancelamento por senha.
