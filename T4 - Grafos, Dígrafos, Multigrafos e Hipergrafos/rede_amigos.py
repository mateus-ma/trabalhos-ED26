from collections import deque


class Vertice:
    def __init__(self, chave, dado=None):
        self.chave = chave  # Identificador único (ex: "P1")
        self.dado = dado    # Registro/informação do nó (ex: "Ana")


class GrafoListaAdjacencia:
    def __init__(self):
        self.vertices = {}  # chave -> objeto Vertice
        self.adj = {}       # chave -> lista de chaves vizinhas

    def adicionar_vertice(self, chave, dado=None):
        if chave not in self.vertices:
            self.vertices[chave] = Vertice(chave, dado)
            self.adj[chave] = []

    def adicionar_aresta(self, origem, destino):
        # Em um grafo geral (não direcionado), não há laço (amigo de si mesmo)
        if origem == destino:
            raise ValueError("Grafo geral não permite laço.")

        # Se algum vértice ainda não existir, cria automaticamente
        if origem not in self.vertices:
            self.adicionar_vertice(origem)
        if destino not in self.vertices:
            self.adicionar_vertice(destino)

        # Evita aresta duplicada e liga nos dois sentidos (amizade é mútua)
        if destino not in self.adj[origem]:
            self.adj[origem].append(destino)
            self.adj[destino].append(origem)

    def mostrar_rede(self):
        print("=== Rede de Relacionamentos ===")
        for chave, vizinhos in self.adj.items():
            nome = self.vertices[chave].dado
            nomes_amigos = [self.vertices[v].dado for v in vizinhos]
            print(f"{nome} ({chave}) -> amigos: {nomes_amigos}")

    def bfs_caminho(self, origem, destino):
        """Encontra o menor caminho de apresentações entre origem e destino usando BFS."""
        visitados = {origem}
        fila = deque([origem])
        veio_de = {origem: None}  # Guarda quem apresentou quem

        while fila:
            atual = fila.popleft()

            if atual == destino:
                break

            for vizinho in self.adj[atual]:
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    veio_de[vizinho] = atual
                    fila.append(vizinho)

        # Se o destino nunca foi alcançado, não há caminho
        if destino not in veio_de:
            return None

        # Reconstrói o caminho voltando do destino até a origem
        caminho = []
        passo = destino
        while passo is not None:
            caminho.append(passo)
            passo = veio_de[passo]

        caminho.reverse()
        return caminho


# --- Testando o Problema 1 ---
if __name__ == "__main__":
    rede = GrafoListaAdjacencia()

    # Cadastrando pessoas (chave + dado)
    rede.adicionar_vertice("P1", "Ana")
    rede.adicionar_vertice("P2", "Bruno")
    rede.adicionar_vertice("P3", "Carlos")
    rede.adicionar_vertice("P4", "Diana")
    rede.adicionar_vertice("P5", "Eduardo")
    rede.adicionar_vertice("P6", "Fernanda")

    # Criando amizades
    rede.adicionar_aresta("P1", "P2")  # Ana <-> Bruno
    rede.adicionar_aresta("P2", "P3")  # Bruno <-> Carlos
    rede.adicionar_aresta("P3", "P4")  # Carlos <-> Diana
    rede.adicionar_aresta("P2", "P5")  # Bruno <-> Eduardo
    rede.adicionar_aresta("P5", "P6")  # Eduardo <-> Fernanda

    rede.mostrar_rede()

    # Queremos apresentar Ana (P1) para Fernanda (P6)
    caminho = rede.bfs_caminho("P1", "P6")

    print("\n=== Resultado da Busca (BFS) ===")
    if caminho:
        nomes = [rede.vertices[c].dado for c in caminho]
        print("Caminho de apresentações:", " -> ".join(nomes))
    else:
        print("Não existe conexão entre essas pessoas.")