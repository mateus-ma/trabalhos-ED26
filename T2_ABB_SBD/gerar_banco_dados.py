"""
===============================================================================
Script para Geração de Massa de Dados Ilustrativa e Execução de Testes
para o Sistema de Banco de Dados Simples (SBD) com Índice ABB (Tarefa 06 - MAE014)
===============================================================================
"""

import os
import random
from datetime import datetime, timedelta
from typing import List, Optional
from arvore_binaria_busca_sbd import Registro, BancoDeDadosSimples

# Nomes e Sobrenomes para gerar nomes realistas em português
NOMES = [
    "Ana", "Bruno", "Carlos", "Daniela", "Eduardo", "Fernanda", "Gabriel", "Helena",
    "Igor", "Juliana", "Lucas", "Mariana", "Nicolas", "Olivia", "Paulo", "Rafaela",
    "Rodrigo", "Sofia", "Thiago", "Beatriz", "Vitor", "Camila", "Diego", "Leticia"
]

SOBRENOMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Rodrigues", "Ferreira", "Alves", "Pereira",
    "Lima", "Gomes", "Costa", "Ribeiro", "Martins", "Carvalho", "Almeida", "Lopes",
    "Soares", "Fernandes", "Vieira", "Barbosa", "Rocha", "Dias", "Nascimento", "Andrade"
]

def gerar_cpf_valido_ficticio(idx: int) -> str:
    """Gera um CPF fictício formatado com 11 dígitos garantindo unicidade pelo índice."""
    base = 100000000 + idx
    return f"{base:09d}00"

def gerar_data_nascimento_aleatoria(ano_inicio: int = 1970, ano_fim: int = 2005) -> str:
    """Gera uma data de nascimento no formato YYYY-MM-DD."""
    inicio = datetime(ano_inicio, 1, 1)
    dias = (datetime(ano_fim, 12, 31) - inicio).days
    data_random = inicio + timedelta(days=random.randint(0, dias))
    return data_random.strftime("%Y-%m-%d")

def gerar_banco_dados_exemplo(caminho_arquivo: str, quantidade: int = 50, seed: int = 42) -> List[Registro]:
    """
    Gera um arquivo de texto com 'quantidade' registros fictícios de pessoas.
    Garante algumas datas duplicadas para testar a busca de múltiplos registros por chave.
    """
    random.seed(seed)
    registros = []
    
    # Conjunto pré-definido de algumas datas fixas para forçar duplicatas propositais no teste
    datas_fixas = ["1992-05-20", "1988-11-15", "2000-01-10"]

    with open(caminho_arquivo, "w", encoding="utf-8") as f:
        for i in range(quantidade):
            cpf = gerar_cpf_valido_ficticio(i + 1)
            nome = f"{random.choice(NOMES)} {random.choice(SOBRENOMES)} {random.choice(SOBRENOMES)}"
            
            # Força datas repetidas a cada ~10 registros para testar a busca por data com duplicatas
            if i % 10 == 0:
                data_nasc = datas_fixas[(i // 10) % len(datas_fixas)]
            else:
                data_nasc = gerar_data_nascimento_aleatoria()
                
            reg = Registro(cpf, nome, data_nasc)
            registros.append(reg)
            f.write(reg.para_linha_txt())
            
    print(f"✔ Arquivo de massa de dados '{caminho_arquivo}' criado com sucesso ({quantidade} registros).")
    return registros

def demonstrar_testes_com_massa(caminho_dados: str):
    """Executa os cenários de teste com o BancoDeDadosSimples e o arquivo gerado."""
    print("\n" + "="*70)
    print(" INICIANDO BATERIA DE TESTES NO SBD COM A MASSA DE DADOS")
    print("="*70)

    # 1. Inicializar SBD e Criar Índices
    sbd = BancoDeDadosSimples(caminho_dados)
    print("\n1. Criando índices ABB na memória...")
    sbd.criar_indice("cpf")
    sbd.criar_indice("data_nasc")
    print("   -> Índices criados para os campos: 'cpf' e 'data_nasc'")

    # 2. Teste de Busca Única por CPF
    cpf_teste = "10000000500"
    print(f"\n2. Testando busca rápida por CPF ({cpf_teste})...")
    resultados_cpf = sbd.buscar_por_chave(cpf_teste, campo_indice="cpf")
    for r in resultados_cpf:
        print(f"   [ENCONTRADO] {r}")

    # 3. Teste de Busca com Chaves Duplicadas (Data de Nascimento)
    data_teste = "1992-05-20"
    print(f"\n3. Testando busca por Data de Nascimento com registros duplicados ({data_teste})...")
    resultados_data = sbd.buscar_por_chave(data_teste, campo_indice="data_nasc")
    print(f"   Encontrados {len(resultados_data)} registro(s) para a data {data_teste}:")
    for r in resultados_data:
        print(f"   [ENCONTRADO] {r}")

    # 4. Teste de Inserção de Novo Registro
    print("\n4. Inserindo novo registro dinamicamente...")
    novo = Registro("99999999999", "Maria Eduarda Teste", "1999-09-09")
    sbd.inserir_registro(novo)
    busca_novo = sbd.buscar_por_chave("99999999999", campo_indice="cpf")
    print(f"   [CONFIRMAÇÃO DE INSERÇÃO] {busca_novo[0] if busca_novo else 'Não encontrado'}")

    # 5. Teste de Deleção Lógica
    print(f"\n5. Removendo registro por CPF ({cpf_teste})...")
    deletado = sbd.deletar_registro(cpf_teste, campo_indice="cpf")
    print(f"   Status da deleção: {deletado}")
    busca_pos_deletado = sbd.buscar_por_chave(cpf_teste, campo_indice="cpf")
    print(f"   Busca pós-deleção: {busca_pos_deletado} (Deve estar vazia)")

    # 6. Gerando Arquivo Ordenado por CPF
    caminho_ordenado = "banco_dados_ordenado_cpf.txt"
    print(f"\n6. Gerando arquivo ordenado por CPF em '{caminho_ordenado}'...")
    sbd.gerar_arquivo_ordenado(caminho_ordenado, campo_indice="cpf")
    
    # Mostra as primeiras 5 linhas do arquivo ordenado
    print("   Primeiras 5 linhas do arquivo ordenado por CPF:")
    with open(caminho_ordenado, "r", encoding="utf-8") as f:
        for _ in range(5):
            print("   " + f.readline().strip())

    print("\n" + "="*70)
    print(" BATERIA DE TESTES FINALIZADA COM SUCESSO!")
    print("="*70)

if __name__ == "__main__":
    caminho_massa = "banco_dados_ilustrativo.txt"
    gerar_banco_dados_exemplo(caminho_massa, quantidade=50)
    demonstrar_testes_com_massa(caminho_massa)
