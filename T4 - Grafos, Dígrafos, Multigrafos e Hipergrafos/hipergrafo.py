from grafos import Vertice


class Hiperaresta:
    def __init__(self, nome, vertices):
        self.nome = nome
        self.vertices = list(vertices)


class Hipergrafo:
    """
    Hipergrafo H(V, E) com suporte aos 4 tipos de armazenamento:
    'matriz_incidencia', 'lista_arestas', 'lista_adjacencia' e 'matriz_adjacencia'.
    """

    def __init__(self, armazenamento="matriz_incidencia"):
        validos = ("matriz_incidencia", "lista_arestas", "lista_adjacencia", "matriz_adjacencia")
        if armazenamento not in validos:
            raise ValueError(f"Armazenamento inválido. Use: {validos}")

        self.armazenamento = armazenamento
        self.vertices = {}
        self.chaves = []
        self.indice = {}
        self.hiperarestas = []

        # Estruturas internas
        self.adj = {}              # lista_adjacencia: vertice -> lista de hiperarestas
        self.matriz_inc = []       # matriz_incidencia: V x H (1 se vertice pertence à hiperaresta)
        self.matriz_adj = []       # matriz_adjacencia: V x V (projeção em clique)

    def adicionar_vertice(self, chave, dado=None):
        if chave not in self.vertices:
            self.vertices[chave] = Vertice(chave, dado)
            pos = len(self.chaves)
            self.indice[chave] = pos
            self.chaves.append(chave)

            self.adj[chave] = []
            self.matriz_inc.append([0] * len(self.hiperarestas))
            for linha in self.matriz_adj:
                linha.append(0)
            self.matriz_adj.append([0] * (pos + 1))

    def adicionar_hiperaresta(self, nome, lista_vertices):
        if len(lista_vertices) < 2:
            raise ValueError("Uma hiperaresta precisa ligar pelo menos 2 vértices.")

        for v in lista_vertices:
            if v not in self.vertices:
                self.adicionar_vertice(v)

        h = Hiperaresta(nome, lista_vertices)
        self.hiperarestas.append(h)

        # Atualiza Lista de Adjacência
        for v in lista_vertices:
            self.adj[v].append(h)

        # Atualiza Matriz de Incidência (coluna nova)
        for chave, linha in zip(self.chaves, self.matriz_inc):
            linha.append(1 if chave in lista_vertices else 0)

        # Atualiza Matriz de Adjacência (expansão em clique entre os vértices da hiperaresta)
        for i in range(len(lista_vertices)):
            for j in range(i + 1, len(lista_vertices)):
                u = self.indice[lista_vertices[i]]
                w = self.indice[lista_vertices[j]]
                self.matriz_adj[u][w] += 1
                self.matriz_adj[w][u] += 1

    def mostrar_resumo(self):
        print(f"=== Hipergrafo ({self.armazenamento}) ===")
        print("Entidades (Vértices):", [self.vertices[c].dado for c in self.chaves])
        for h in self.hiperarestas:
            tipo = {2: "Binário", 3: "Ternário", 4: "Quaternário"}.get(len(h.vertices), f"{len(h.vertices)}-ário")
            nomes = [self.vertices[c].dado for c in h.vertices]
            print(f"  Relacionamento '{h.nome}' ({tipo}): {nomes}")

        if self.armazenamento == "matriz_incidencia":
            print("\nMatriz de Incidência (linhas = entidades, colunas = relacionamentos):")
            cabecalho = "              " + "  ".join(f"{h.nome[:10]:>10}" for h in self.hiperarestas)
            print(cabecalho)
            for chave, linha in zip(self.chaves, self.matriz_inc):
                nome = self.vertices[chave].dado
                valores = "  ".join(f"{v:>10}" for v in linha)
                print(f"{nome:14}{valores}")


def desenhar_mer(hipergrafo):
    try:
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, Polygon
    except ImportError:
        print("(Instale matplotlib com 'pip install matplotlib' para gerar a imagem do MER.)")
        return

    # Posições das entidades (retângulos) e dos relacionamentos (losangos)
    pos_entidades = {
        "E1": (1.0, 4.0),  # Aluno
        "E2": (1.0, 1.0),  # Periodo
        "E3": (5.0, 2.5),  # Disciplina (participa dos dois relacionamentos)
        "E4": (9.0, 4.2),  # Professor
        "E5": (9.0, 2.5),  # Sala
        "E6": (9.0, 0.8),  # Horario
    }
    pos_relacoes = {
        "Matricula": (2.8, 2.5),       # Ternário: Aluno, Periodo, Disciplina
        "Alocacao_Aula": (7.0, 2.5),   # Quaternário: Disciplina, Professor, Sala, Horario
    }

    fig, ax = plt.subplots(figsize=(11, 5.5))

    # Desenha as linhas conectando entidades e relacionamentos
    for h in hipergrafo.hiperarestas:
        rx, ry = pos_relacoes[h.nome]
        for chave in h.vertices:
            ex, ey = pos_entidades[chave]
            ax.plot([rx, ex], [ry, ey], color="#444444", lw=1.8, zorder=1)

    # Desenha Entidades (retângulos azuis)
    for chave, (x, y) in pos_entidades.items():
        nome = hipergrafo.vertices[chave].dado
        ret = Rectangle((x - 0.8, y - 0.35), 1.6, 0.7, facecolor="#DCEEFF", edgecolor="#1E6091", lw=2, zorder=2)
        ax.add_patch(ret)
        ax.text(x, y, nome, ha="center", va="center", fontweight="bold", fontsize=10, zorder=3)

    # Desenha Relacionamentos (losangos amarelos)
    for h in hipergrafo.hiperarestas:
        x, y = pos_relacoes[h.nome]
        losango = Polygon(
            [(x, y + 0.55), (x + 1.05, y), (x, y - 0.55), (x - 1.05, y)],
            facecolor="#FFF3CD",
            edgecolor="#B07D00",
            lw=2,
            zorder=2,
        )
        ax.add_patch(losango)
        ax.text(x, y, h.nome, ha="center", va="center", fontweight="bold", fontsize=9, zorder=3)

    ax.set_xlim(-0.2, 10.2)
    ax.set_ylim(-0.2, 5.2)
    ax.set_title("Diagrama MER representado como Hipergrafo (Relacionamento Ternário e Quaternário)")
    ax.axis("off")
    plt.tight_layout()
    plt.savefig("diagrama_mer.png", dpi=150)
    print("Imagem salva em: diagrama_mer.png")


if __name__ == "__main__":
    mer = Hipergrafo(armazenamento="matriz_incidencia")

    # Entidades do sistema universitário
    mer.adicionar_vertice("E1", "Aluno")
    mer.adicionar_vertice("E2", "Periodo")
    mer.adicionar_vertice("E3", "Disciplina")
    mer.adicionar_vertice("E4", "Professor")
    mer.adicionar_vertice("E5", "Sala")
    mer.adicionar_vertice("E6", "Horario")

    # Relacionamento TERNÁRIO (3 entidades)
    mer.adicionar_hiperaresta("Matricula", ["E1", "E2", "E3"])

    # Relacionamento QUATERNÁRIO (4 entidades)
    mer.adicionar_hiperaresta("Alocacao_Aula", ["E3", "E4", "E5", "E6"])

    mer.mostrar_resumo()
    desenhar_mer(mer)