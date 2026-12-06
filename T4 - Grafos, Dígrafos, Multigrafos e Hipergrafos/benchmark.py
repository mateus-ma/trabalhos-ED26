import random
import time
import tracemalloc
from grafos import Grafo, ARMAZENAMENTOS


def gerar_arestas(num_vertices, num_arestas, semente=42):
    """Gera sempre o mesmo conjunto de arestas únicas (sem laços) para teste justo."""
    rng = random.Random(semente)
    arestas = set()

    # Garante que o grafo seja conexo criando uma "espinha dorsal" primeiro
    for i in range(num_vertices - 1):
        arestas.add((i, i + 1))

    # Completa com arestas aleatórias até atingir a quantidade desejada
    while len(arestas) < num_arestas:
        u = rng.randrange(num_vertices)
        v = rng.randrange(num_vertices)
        if u != v:
            par = (min(u, v), max(u, v))
            arestas.add(par)

    return [(f"V{u}", f"V{v}") for u, v in arestas]


def medir_armazenamento(tipo, num_vertices, lista_arestas, repeticoes_busca=15):
    """Mede memória na construção e tempos de inserção, BFS e DFS."""
    # --- 1. Tempo e memória de construção ---
    tracemalloc.start()
    inicio = time.perf_counter()

    g = Grafo(armazenamento=tipo)
    for i in range(num_vertices):
        g.adicionar_vertice(f"V{i}")
    for u, v in lista_arestas:
        g.adicionar_aresta(u, v)

    tempo_construcao_ms = (time.perf_counter() - inicio) * 1000
    _, pico_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    memoria_kb = pico_bytes / 1024

    # --- 2. Tempo médio de BFS ---
    inicio = time.perf_counter()
    for _ in range(repeticoes_busca):
        g.bfs("V0")
    tempo_bfs_ms = ((time.perf_counter() - inicio) / repeticoes_busca) * 1000

    # --- 3. Tempo médio de DFS ---
    inicio = time.perf_counter()
    for _ in range(repeticoes_busca):
        g.dfs("V0")
    tempo_dfs_ms = ((time.perf_counter() - inicio) / repeticoes_busca) * 1000

    return {
        "construcao_ms": tempo_construcao_ms,
        "bfs_ms": tempo_bfs_ms,
        "dfs_ms": tempo_dfs_ms,
        "memoria_kb": memoria_kb,
    }


def gerar_graficos(resultados_esparso, resultados_denso):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        print("(Instale matplotlib com 'pip install matplotlib' para gerar os gráficos.)")
        return

    tipos = list(ARMAZENAMENTOS.keys())
    nomes_curtos = ["Lista\nArestas", "Lista\nAdjacência", "Matriz\nAdjacência", "Matriz\nIncidência"]
    x = list(range(len(tipos)))
    largura = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8))

    # Gráfico 1: Tempo médio da BFS (ms)
    bfs_esp = [resultados_esparso[t]["bfs_ms"] for t in tipos]
    bfs_den = [resultados_denso[t]["bfs_ms"] for t in tipos]
    ax1.bar([i - largura / 2 for i in x], bfs_esp, largura, label="Esparso (240 arestas)", color="#4A90E2")
    ax1.bar([i + largura / 2 for i in x], bfs_den, largura, label="Denso (1.800 arestas)", color="#E67E22")
    ax1.set_title("Tempo Médio da Busca em Largura (BFS)")
    ax1.set_ylabel("Tempo (ms) — menor é melhor")
    ax1.set_xticks(x)
    ax1.set_xticklabels(nomes_curtos)
    ax1.legend()
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Gráfico 2: Pico de Memória (KB)
    mem_esp = [resultados_esparso[t]["memoria_kb"] for t in tipos]
    mem_den = [resultados_denso[t]["memoria_kb"] for t in tipos]
    ax2.bar([i - largura / 2 for i in x], mem_esp, largura, label="Esparso (240 arestas)", color="#2ECC71")
    ax2.bar([i + largura / 2 for i in x], mem_den, largura, label="Denso (1.800 arestas)", color="#9B59B6")
    ax2.set_title("Consumo de Memória na Construção")
    ax2.set_ylabel("Memória Pico (KB) — menor é melhor")
    ax2.set_xticks(x)
    ax2.set_xticklabels(nomes_curtos)
    ax2.legend()
    ax2.grid(axis="y", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.savefig("benchmark_resultados.png", dpi=150)
    print("\nGráfico salvo em: benchmark_resultados.png")


def rodar_cenario(titulo, num_vertices, num_arestas):
    print(f"\n=== {titulo} (V={num_vertices}, E={num_arestas}) ===")
    print(f"{'Armazenamento':20} | {'Constr. (ms)':>12} | {'BFS (ms)':>9} | {'DFS (ms)':>9} | {'Memória (KB)':>12}")
    print("-" * 74)

    arestas = gerar_arestas(num_vertices, num_arestas)
    resultados = {}

    for tipo in ARMAZENAMENTOS:
        r = medir_armazenamento(tipo, num_vertices, arestas)
        resultados[tipo] = r
        print(
            f"{tipo:20} | {r['construcao_ms']:12.2f} | {r['bfs_ms']:9.3f} | "
            f"{r['dfs_ms']:9.3f} | {r['memoria_kb']:12.1f}"
        )

    return resultados


if __name__ == "__main__":
    res_esparso = rodar_cenario("CENÁRIO 1: GRAFO ESPARSO", num_vertices=120, num_arestas=240)
    res_denso = rodar_cenario("CENÁRIO 2: GRAFO DENSO", num_vertices=120, num_arestas=1800)
    gerar_graficos(res_esparso, res_denso)