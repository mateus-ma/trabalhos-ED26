from grafos import Multigrafo, ARMAZENAMENTOS


def criar_automato(armazenamento="lista_adjacencia"):
    auto = Multigrafo(armazenamento=armazenamento, direcionado=True)

    # Estados q0 até q8: o 'dado' indica se é estado final (True só em q8)
    for i in range(9):
        estado = f"q{i}"
        auto.adicionar_vertice(estado, dado=(estado == "q8"))

    digitos = "0123456789"

    def ligar_varios(origem, destino, caracteres):
        for c in caracteres:
            auto.adicionar_aresta(origem, destino, rotulo=c)

    # Tabela de transições do enunciado
    # q0: início da leitura
    ligar_varios("q0", "q1", "+-")
    ligar_varios("q0", "q2", digitos)
    ligar_varios("q0", "q3", ".")

    # q1: leu sinal da mantissa
    ligar_varios("q1", "q2", digitos)
    ligar_varios("q1", "q3", ".")

    # q2: lendo parte inteira da mantissa
    ligar_varios("q2", "q2", digitos)  # laço
    ligar_varios("q2", "q4", ".")
    ligar_varios("q2", "q6", "eE")

    # q3: leu ponto decimal sem parte inteira
    ligar_varios("q3", "q5", digitos)

    # q4: leu ponto decimal após dígitos inteiros
    ligar_varios("q4", "q5", digitos)
    ligar_varios("q4", "q6", "eE")

    # q5: lendo parte fracionária da mantissa
    ligar_varios("q5", "q5", digitos)  # laço
    ligar_varios("q5", "q6", "eE")

    # q6: leu indicador de expoente (e ou E)
    ligar_varios("q6", "q7", "+-")
    ligar_varios("q6", "q8", digitos)

    # q7: leu sinal do expoente
    ligar_varios("q7", "q8", digitos)

    # q8 (FINAL): lendo dígitos do expoente
    ligar_varios("q8", "q8", digitos)  # laço

    return auto


def validar_numero(automato, texto):
    """Percorre o multigrafo caractere por caractere a partir de q0."""
    estado_atual = "q0"
    caminho = [estado_atual]

    for caractere in texto:
        proximo = None
        for vizinho, aresta in automato.obter_vizinhos(estado_atual):
            if aresta.rotulo == caractere:
                proximo = vizinho
                break

        # Estado de erro: caractere não corresponde a nenhuma transição de saída
        if proximo is None:
            return False, caminho + ["ERRO"]

        estado_atual = proximo
        caminho.append(estado_atual)

    eh_final = automato.obter_vertice(estado_atual).dado
    return eh_final, caminho


if __name__ == "__main__":
    testes = [
        "1.5e10",     # válido
        "-3.14E-2",   # válido
        "+.5e+3",     # válido
        "42e0",       # válido
        "5.E2",       # válido
        "123",        # inválido (sem expoente)
        ".e5",        # inválido (ponto sem dígitos)
        "1.2e",       # inválido (expoente vazio)
        "--1e2",      # inválido (dois sinais)
        "1.2e3.4",    # inválido (ponto no expoente)
    ]

    # Testa usando Lista de Adjacência e mostra o caminho percorrido
    automato = criar_automato("lista_adjacencia")
    print("=== Validação de Números em Notação Científica ===")
    for s in testes:
        aceito, trilha = validar_numero(automato, s)
        status = "ACEITO  " if aceito else "REJEITADO"
        print(f"'{s:10}' -> {status} | trilha: {' -> '.join(trilha)}")

    # Confere se os 4 tipos de armazenamento produzem o mesmo resultado
    print("\n=== Conferindo consistência nos 4 armazenamentos ===")
    for tipo in ARMAZENAMENTOS:
        a = criar_automato(tipo)
        resultados = [validar_numero(a, s)[0] for s in testes]
        print(f"{tipo:18}: {resultados}")