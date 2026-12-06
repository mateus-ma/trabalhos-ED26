from collections import deque


# ==========================================
# 1. MODELOS BÁSICOS (NÓ E LIGAÇÃO)
# ==========================================

class Vertice:
    def __init__(self, chave, dado=None):
        self.chave = chave  # Identificador único (ex: "P1", "q0")
        self.dado = dado    # Informação extra (ex: "Ana", True/False)


class Aresta:
    def __init__(self, origem, destino, peso=1, rotulo=None):
        self.origem = origem
        self.destino = destino
        self.peso = peso      # Usado no mapa de ruas (distância)
        self.rotulo = rotulo  # Usado no autômato (ex: '+', '-', '0')


# ==========================================
# 2. OS 4 TIPOS DE ARMAZENAMENTO
# ==========================================

class ListaArestas:
    """Guarda apenas uma lista simples com todas as arestas."""

    def __init__(self, direcionado=False):
        self.direcionado = direcionado
        self.vertices = {}
        self.arestas = []

    def adicionar_vertice(self, vertice):
        if vertice.chave not in self.vertices:
            self.vertices[vertice.chave] = vertice

    def existe_aresta(self, origem, destino):
        for a in self.arestas:
            if a.origem == origem and a.destino == destino:
                return True
            if not self.direcionado and a.origem == destino and a.destino == origem:
                return True
        return False

    def adicionar_aresta(self, aresta, permite_paralelas=False):
        if not permite_paralelas and self.existe_aresta(aresta.origem, aresta.destino):
            raise ValueError(f"Aresta já existe entre {aresta.origem} e {aresta.destino}.")
        self.arestas.append(aresta)

    def obter_vizinhos(self, chave):
        vizinhos = []
        for a in self.arestas:
            if a.origem == chave:
                vizinhos.append((a.destino, a))
            elif not self.direcionado and a.destino == chave:
                vizinhos.append((a.origem, a))
        return vizinhos


class ListaAdjacencia:
    """Cada vértice tem sua própria lista de vizinhos (dicionário)."""

    def __init__(self, direcionado=False):
        self.direcionado = direcionado
        self.vertices = {}
        self.adj = {}
        self.arestas = []

    def adicionar_vertice(self, vertice):
        if vertice.chave not in self.vertices:
            self.vertices[vertice.chave] = vertice
            self.adj[vertice.chave] = []

    def existe_aresta(self, origem, destino):
        for vizinho, _ in self.adj[origem]:
            if vizinho == destino:
                return True
        return False

    def adicionar_aresta(self, aresta, permite_paralelas=False):
        if not permite_paralelas and self.existe_aresta(aresta.origem, aresta.destino):
            raise ValueError(f"Aresta já existe entre {aresta.origem} e {aresta.destino}.")
        self.arestas.append(aresta)
        self.adj[aresta.origem].append((aresta.destino, aresta))
        if not self.direcionado and aresta.origem != aresta.destino:
            self.adj[aresta.destino].append((aresta.origem, aresta))

    def obter_vizinhos(self, chave):
        return self.adj[chave]


class MatrizAdjacencia:
    """Tabela V x V. Cada célula guarda uma lista de arestas entre i e j."""

    def __init__(self, direcionado=False):
        self.direcionado = direcionado
        self.vertices = {}
        self.chaves = []   # Converte número da linha -> chave do vértice
        self.indice = {}   # Converte chave do vértice -> número da linha
        self.matriz = []
        self.arestas = []

    def adicionar_vertice(self, vertice):
        if vertice.chave not in self.vertices:
            self.vertices[vertice.chave] = vertice
            pos = len(self.chaves)
            self.indice[vertice.chave] = pos
            self.chaves.append(vertice.chave)

            # Adiciona uma nova coluna vazia em todas as linhas antigas
            for linha in self.matriz:
                linha.append([])
            # Adiciona a nova linha no final
            self.matriz.append([[] for _ in range(pos + 1)])

    def existe_aresta(self, origem, destino):
        i = self.indice[origem]
        j = self.indice[destino]
        return len(self.matriz[i][j]) > 0

    def adicionar_aresta(self, aresta, permite_paralelas=False):
        i = self.indice[aresta.origem]
        j = self.indice[aresta.destino]
        if not permite_paralelas and len(self.matriz[i][j]) > 0:
            raise ValueError(f"Aresta já existe entre {aresta.origem} e {aresta.destino}.")
        self.arestas.append(aresta)
        self.matriz[i][j].append(aresta)
        if not self.direcionado and i != j:
            self.matriz[j][i].append(aresta)

    def obter_vizinhos(self, chave):
        i = self.indice[chave]
        vizinhos = []
        for j, lista_arestas in enumerate(self.matriz[i]):
            for a in lista_arestas:
                vizinhos.append((self.chaves[j], a))
        return vizinhos


class MatrizIncidencia:
    """
    Tabela V x E (linhas = vértices, colunas = arestas).
    Não direcionado: 1 nas pontas (2 se for laço).
    Direcionado: -1 na saída, +1 na entrada (2 se for laço).
    """

    def __init__(self, direcionado=False):
        self.direcionado = direcionado
        self.vertices = {}
        self.chaves = []
        self.indice = {}
        self.matriz = []
        self.arestas = []

    def adicionar_vertice(self, vertice):
        if vertice.chave not in self.vertices:
            self.vertices[vertice.chave] = vertice
            pos = len(self.chaves)
            self.indice[vertice.chave] = pos
            self.chaves.append(vertice.chave)
            # Nova linha preenchida com zeros para as arestas que já existem
            self.matriz.append([0] * len(self.arestas))

    def existe_aresta(self, origem, destino):
        i = self.indice[origem]
        j = self.indice[destino]
        for col in range(len(self.arestas)):
            if i == j and self.matriz[i][col] == 2:
                return True
            if self.direcionado:
                if self.matriz[i][col] == -1 and self.matriz[j][col] == 1:
                    return True
            else:
                if i != j and self.matriz[i][col] == 1 and self.matriz[j][col] == 1:
                    return True
        return False

    def adicionar_aresta(self, aresta, permite_paralelas=False):
        if not permite_paralelas and self.existe_aresta(aresta.origem, aresta.destino):
            raise ValueError(f"Aresta já existe entre {aresta.origem} e {aresta.destino}.")

        i = self.indice[aresta.origem]
        j = self.indice[aresta.destino]
        self.arestas.append(aresta)

        # Cria uma nova coluna com zeros para essa aresta
        for linha in self.matriz:
            linha.append(0)

        if i == j:
            self.matriz[i][-1] = 2
        elif self.direcionado:
            self.matriz[i][-1] = -1
            self.matriz[j][-1] = 1
        else:
            self.matriz[i][-1] = 1
            self.matriz[j][-1] = 1

    def obter_vizinhos(self, chave):
        i = self.indice[chave]
        vizinhos = []
        for col, valor in enumerate(self.matriz[i]):
            if valor == 0:
                continue
            aresta = self.arestas[col]
            if valor == 2:
                vizinhos.append((chave, aresta))
            elif self.direcionado and valor == -1:
                for linha in range(len(self.chaves)):
                    if self.matriz[linha][col] == 1:
                        vizinhos.append((self.chaves[linha], aresta))
                        break
            elif not self.direcionado and valor == 1:
                for linha in range(len(self.chaves)):
                    if linha != i and self.matriz[linha][col] == 1:
                        vizinhos.append((self.chaves[linha], aresta))
                        break
        return vizinhos


# Mapa para escolher o armazenamento pelo nome
ARMAZENAMENTOS = {
    "lista_arestas": ListaArestas,
    "lista_adjacencia": ListaAdjacencia,
    "matriz_adjacencia": MatrizAdjacencia,
    "matriz_incidencia": MatrizIncidencia,
}


# ==========================================
# 3. HIERARQUIA DE CLASSES DE GRAFOS
# ==========================================

class GrafoBase:
    def __init__(self, armazenamento="lista_adjacencia", direcionado=False,
                 permite_laco=False, permite_paralelas=False):
        if armazenamento not in ARMAZENAMENTOS:
            raise ValueError(f"Armazenamento inválido. Use: {list(ARMAZENAMENTOS.keys())}")

        self.nome_armazenamento = armazenamento
        self.direcionado = direcionado
        self.permite_laco = permite_laco
        self.permite_paralelas = permite_paralelas
        self.estrutura = ARMAZENAMENTOS[armazenamento](direcionado=direcionado)

    def adicionar_vertice(self, chave, dado=None):
        v = Vertice(chave, dado)
        self.estrutura.adicionar_vertice(v)

    def adicionar_aresta(self, origem, destino, peso=1, rotulo=None):
        if not self.permite_laco and origem == destino:
            raise ValueError("Este tipo de grafo não permite laço.")
        if origem not in self.estrutura.vertices:
            self.adicionar_vertice(origem)
        if destino not in self.estrutura.vertices:
            self.adicionar_vertice(destino)

        aresta = Aresta(origem, destino, peso=peso, rotulo=rotulo)
        self.estrutura.adicionar_aresta(aresta, permite_paralelas=self.permite_paralelas)

    def obter_vertice(self, chave):
        return self.estrutura.vertices[chave]

    def obter_vizinhos(self, chave):
        return self.estrutura.obter_vizinhos(chave)

    # --- ALGORITMO 1: BUSCA EM LARGURA (BFS) ---
    def bfs(self, origem):
        visitados = {origem}
        fila = deque([origem])
        ordem = []
        veio_de = {origem: None}

        while fila:
            atual = fila.popleft()
            ordem.append(atual)
            for vizinho, _ in self.obter_vizinhos(atual):
                if vizinho not in visitados:
                    visitados.add(vizinho)
                    veio_de[vizinho] = atual
                    fila.append(vizinho)

        return ordem, veio_de

    # --- ALGORITMO 2: BUSCA EM PROFUNDIDADE (DFS) ---
    def dfs(self, origem):
        visitados = set()
        pilha = [origem]
        ordem = []

        while pilha:
            atual = pilha.pop()
            if atual not in visitados:
                visitados.add(atual)
                ordem.append(atual)
                # Inverte os vizinhos para visitar na ordem natural
                for vizinho, _ in reversed(self.obter_vizinhos(atual)):
                    if vizinho not in visitados:
                        pilha.append(vizinho)

        return ordem

    # --- AUXILIAR PARA MONTAR O CAMINHO DA BFS ---
    def menor_caminho_passos(self, origem, destino):
        _, veio_de = self.bfs(origem)
        if destino not in veio_de:
            return None
        caminho = []
        passo = destino
        while passo is not None:
            caminho.append(passo)
            passo = veio_de[passo]
        caminho.reverse()
        return caminho


class Grafo(GrafoBase):
    """Grafo geral G(V, E): não direcionado, sem laços e sem paralelas."""
    def __init__(self, armazenamento="lista_adjacencia"):
        super().__init__(armazenamento, direcionado=False,
                         permite_laco=False, permite_paralelas=False)


class Digrafo(GrafoBase):
    """Dígrafo D(V, E): direcionado, sem laços e sem paralelas."""
    def __init__(self, armazenamento="lista_adjacencia"):
        super().__init__(armazenamento, direcionado=True,
                         permite_laco=False, permite_paralelas=False)


class Multigrafo(GrafoBase):
    """Multigrafo com laço M(V, E): permite arestas paralelas e laços."""
    def __init__(self, armazenamento="lista_adjacencia", direcionado=True):
        super().__init__(armazenamento, direcionado=direcionado,
                         permite_laco=True, permite_paralelas=True)


# ==========================================
# TESTE RÁPIDO: PROBLEMA 1 NOS 4 ARMAZENAMENTOS
# ==========================================
if __name__ == "__main__":
    for tipo in ARMAZENAMENTOS:
        rede = Grafo(armazenamento=tipo)

        pessoas = [("P1", "Ana"), ("P2", "Bruno"), ("P3", "Carlos"),
                   ("P4", "Diana"), ("P5", "Eduardo"), ("P6", "Fernanda")]
        for chave, nome in pessoas:
            rede.adicionar_vertice(chave, nome)

        amizades = [("P1", "P2"), ("P2", "P3"), ("P3", "P4"),
                    ("P2", "P5"), ("P5", "P6")]
        for u, v in amizades:
            rede.adicionar_aresta(u, v)

        ordem_bfs, _ = rede.bfs("P1")
        ordem_dfs = rede.dfs("P1")
        caminho = rede.menor_caminho_passos("P1", "P6")
        nomes_caminho = [rede.obter_vertice(c).dado for c in caminho]

        print(f"=== {tipo} ===")
        print("  BFS:", ordem_bfs)
        print("  DFS:", ordem_dfs)
        print("  Apresentação (Ana -> Fernanda):", " -> ".join(nomes_caminho))