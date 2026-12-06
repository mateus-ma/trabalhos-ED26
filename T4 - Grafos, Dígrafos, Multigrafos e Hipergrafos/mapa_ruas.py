import heapq
from grafos import Digrafo, ARMAZENAMENTOS


def dijkstra(grafo, origem, destino):
    """Calcula a menor distância e o menor caminho entre origem e destino."""
    distancias = {v: float("inf") for v in grafo.estrutura.vertices}
    veio_de = {v: None for v in grafo.estrutura.vertices}
    distancias[origem] = 0

    # Fila de prioridade: guarda pares (distancia_acumulada, vertice)
    fila = [(0, origem)]

    while fila:
        dist_atual, atual = heapq.heappop(fila)

        if dist_atual > distancias[atual]:
            continue

        if atual == destino:
            break

        for vizinho, aresta in grafo.obter_vizinhos(atual):
            nova_dist = dist_atual + aresta.peso
            if nova_dist < distancias[vizinho]:
                distancias[vizinho] = nova_dist
                veio_de[vizinho] = atual
                heapq.heappush(fila, (nova_dist, vizinho))

    if distancias[destino] == float("inf"):
        return float("inf"), None

    # Reconstrói o caminho do destino até a origem
    caminho = []
    passo = destino
    while passo is not None:
        caminho.append(passo)
        passo = veio_de[passo]
    caminho.reverse()

    return distancias[destino], caminho


def criar_mapa(armazenamento="lista_adjacencia"):
    mapa = Digrafo(armazenamento=armazenamento)

    # Cruzamentos (chave + nome do local)
    locais = [
        ("A", "Praça Central"),
        ("B", "Av. Principal"),
        ("C", "Hospital"),
        ("D", "Universidade"),
        ("E", "Estação de Metrô"),
        ("F", "Parque"),
    ]
    for chave, nome in locais:
        mapa.adicionar_vertice(chave, nome)

    # Ruas direcionadas com extensão em metros (origem, destino, peso)
    ruas = [
        ("A", "B", 400),
        ("A", "C", 250),
        ("C", "B", 100),
        ("B", "D", 300),
        ("C", "E", 600),
        ("D", "E", 150),
        ("D", "F", 500),
        ("E", "F", 200),
        ("F", "A", 900),
    ]
    for u, v, metros in ruas:
        mapa.adicionar_aresta(u, v, peso=metros)

    return mapa


def desenhar_mapa(mapa, caminho_curto):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("(Instale matplotlib com 'pip install matplotlib' para gerar a imagem do mapa.)")
        return

    # Posições (x, y) fixas para desenhar os cruzamentos na tela
    pos = {
        "A": (0, 2),
        "B": (2, 3),
        "C": (2, 1),
        "D": (4, 3),
        "E": (4, 1),
        "F": (6, 2),
    }

    arestas_caminho = set()
    if caminho_curto:
        for i in range(len(caminho_curto) - 1):
            arestas_caminho.add((caminho_curto[i], caminho_curto[i + 1]))

    fig, ax = plt.subplots(figsize=(9, 5))

    # Desenha as ruas (setas)
    for aresta in mapa.estrutura.arestas:
        x1, y1 = pos[aresta.origem]
        x2, y2 = pos[aresta.destino]
        destaque = (aresta.origem, aresta.destino) in arestas_caminho
        cor = "red" if destaque else "gray"
        largura = 2.8 if destaque else 1.4

        ax.annotate(
            "",
            xy=(x2, y2),
            xytext=(x1, y1),
            arrowprops=dict(arrowstyle="->", color=cor, lw=largura, shrinkA=18, shrinkB=18),
        )
        # Escreve a distância no meio da rua
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ax.text(mx, my + 0.12, f"{aresta.peso}m", fontsize=9, color=cor, ha="center")

    # Desenha os cruzamentos (bolinhas)
    for chave, (x, y) in pos.items():
        nome = mapa.obter_vertice(chave).dado
        ax.scatter(x, y, s=600, color="#4A90E2", zorder=3)
        ax.text(x, y, chave, color="white", fontweight="bold", ha="center", va="center", zorder=4)
        ax.text(x, y - 0.35, nome, fontsize=8, ha="center")

    ax.set_title("Mapa de Ruas (Dígrafo Ponderado - Menor Caminho em Vermelho)")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("mapa_ruas.png", dpi=150)
    print("Imagem salva em: mapa_ruas.png")


if __name__ == "__main__":
    origem, destino = "A", "F"
    ultimo_mapa = None
    ultimo_caminho = None

    for tipo in ARMAZENAMENTOS:
        mapa = criar_mapa(armazenamento=tipo)
        dist, caminho = dijkstra(mapa, origem, destino)
        nomes = [mapa.obter_vertice(c).dado for c in caminho]
        print(f"[{tipo}] Menor caminho {origem}->{destino}: {' -> '.join(nomes)} ({dist}m)")
        ultimo_mapa, ultimo_caminho = mapa, caminho

    desenhar_mapa(ultimo_mapa, ultimo_caminho)