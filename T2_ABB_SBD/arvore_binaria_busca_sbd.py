"""
===============================================================================
UFRJ - Universidade Federal do Rio de Janeiro
DMA/IM - Departamento de Matemática Aplicada do Instituto de Matemática
MAE014 - Tópicos em Ciência de Dados B: Estruturas de Dados e seus Algoritmos
Tarefa 06 – Estruturas de Dados Hierárquica: Árvore Binária de Busca (ABB) e SBD

Descrição:
    Implementação completa de uma Árvore Binária de Busca (ABB / BST) genérica e de
    um Sistema Gerenciador de Banco de Dados Simples (SBD) com indexação por ABB.

Autor: Código desenvolvido para a Tarefa 06 de MAE014.
===============================================================================
"""

import os
from collections import deque
from typing import Any, List, Optional, Tuple, Union, Generator


class Registro:
    """
    Representa um registro de dados (ex: uma Pessoa).
    Implementa o operador de comparação '__lt__' (less than) baseado no campo
    definido como chave de ordenação.
    """

    def __init__(self, cpf: str, nome: str, data_nasc: str, chave_ordem: str = "cpf"):
        # Garantir tamanho fixo / formatação consistente para gravação em arquivo
        self.cpf = str(cpf).strip()
        self.nome = str(nome).strip()
        self.data_nasc = str(data_nasc).strip()
        self.chave_ordem = chave_ordem

    def obter_chave(self, campo: Optional[str] = None) -> Any:
        """Retorna o valor do campo usado como chave de ordenação ou busca."""
        c = campo if campo is not None else self.chave_ordem
        return getattr(self, c)

    def __lt__(self, outro: "Registro") -> bool:
        """Operador 'menor que' baseado na chave de ordenação definida."""
        if not isinstance(outro, Registro):
            return NotImplemented
        return self.obter_chave() < outro.obter_chave()

    def __eq__(self, outro: object) -> bool:
        if not isinstance(outro, Registro):
            return False
        return self.obter_chave() == outro.obter_chave()

    def __str__(self) -> str:
        return f"Registro(CPF={self.cpf}, Nome='{self.nome}', Nasc='{self.data_nasc}')"

    def para_linha_txt(self, delimitador: str = ";") -> str:
        """Converte o registro para uma linha delimitada em formato de texto."""
        return f"{self.cpf}{delimitador}{self.nome}{delimitador}{self.data_nasc}\n"

    @classmethod
    def de_linha_txt(cls, linha: str, delimitador: str = ";", chave_ordem: str = "cpf") -> Optional["Registro"]:
        """Reconstrói um objeto Registro a partir de uma linha de texto."""
        linha_limpa = linha.strip()
        if not linha_limpa or linha_limpa.startswith("[DELETADO]"):
            return None
        partes = linha_limpa.split(delimitador)
        if len(partes) >= 3:
            return cls(cpf=partes[0], nome=partes[1], data_nasc=partes[2], chave_ordem=chave_ordem)
        return None


class ParChaveRef:
    """
    Representa um par (chave, lista_de_referencias) para o índice ABB.
    Suporta múltiplas referências (linhas no arquivo) para a mesma chave.
    """

    def __init__(self, chave: Any, ref_linha: int):
        self.chave = chave
        self.referencias: List[int] = [ref_linha]

    def adicionar_ref(self, ref_linha: int) -> None:
        if ref_linha not in self.referencias:
            self.referencias.append(ref_linha)

    def remover_ref(self, ref_linha: int) -> None:
        if ref_linha in self.referencias:
            self.referencias.remove(ref_linha)

    def __lt__(self, outro: Union["ParChaveRef", Any]) -> bool:
        outra_chave = outro.chave if isinstance(outro, ParChaveRef) else outro
        return self.chave < outra_chave

    def __gt__(self, outro: Union["ParChaveRef", Any]) -> bool:
        outra_chave = outro.chave if isinstance(outro, ParChaveRef) else outro
        return self.chave > outra_chave

    def __eq__(self, outro: Union["ParChaveRef", Any]) -> bool:
        outra_chave = outro.chave if isinstance(outro, ParChaveRef) else outro
        return self.chave == outra_chave

    def __repr__(self) -> str:
        return f"Par({self.chave} -> linhas:{self.referencias})"


class No:
    """
    Nó de uma Árvore Binária de Busca (ABB).
    Pode conter uma instância de Registro ou um ParChaveRef.
    """

    def __init__(self, dado: Union[Registro, ParChaveRef, Any]):
        self.dado = dado
        self.esquerdo: Optional["No"] = None
        self.direito: Optional["No"] = None

    @property
    def chave(self) -> Any:
        if isinstance(self.dado, Registro):
            return self.dado.obter_chave()
        elif isinstance(self.dado, ParChaveRef):
            return self.dado.chave
        return self.dado


class ABB:
    """
    Estrutura de Dados Hierárquica: Árvore Binária de Busca (ABB / BST).
    Gerencia nós independentes de acordo com a especificação da Tarefa 06.
    """

    def __init__(self, iteravel: Optional[Any] = None):
        """
        1. Construtores de ABB:
           - Vazio (raiz nula).
           - Inicializado a partir de um iterador / tipo sequencial.
        """
        self.raiz: Optional[No] = None
        if iteravel is not None:
            for item in iteravel:
                self.inserir(item)

    # -------------------------------------------------------------------------
    # Inserção
    # -------------------------------------------------------------------------
    def inserir(self, dado: Union[Registro, ParChaveRef, Any]) -> None:
        """
        3. Inserção de um objeto Registro ou Par (chave, referência).
        Trata chaves duplicadas agrupando referências no ParChaveRef ou inserindo à direita.
        """
        novo_no = No(dado)
        if self.raiz is None:
            self.raiz = novo_no
            return

        atual = self.raiz
        while True:
            # Caso especial para ParChaveRef com chaves duplicadas
            if isinstance(atual.dado, ParChaveRef) and isinstance(dado, ParChaveRef) and atual.dado.chave == dado.chave:
                for r in dado.referencias:
                    atual.dado.adicionar_ref(r)
                return

            if novo_no.chave < atual.chave:
                if atual.esquerdo is None:
                    atual.esquerdo = novo_no
                    break
                atual = atual.esquerdo
            else:
                if atual.direito is None:
                    atual.direito = novo_no
                    break
                atual = atual.direito

    # -------------------------------------------------------------------------
    # Busca
    # -------------------------------------------------------------------------
    def buscar(self, chave: Any) -> Optional[No]:
        """Busca um nó na ABB dada a sua chave. Retorna o Nó ou None se não encontrar."""
        atual = self.raiz
        while atual is not None:
            if chave == atual.chave:
                return atual
            elif chave < atual.chave:
                atual = atual.esquerdo
            else:
                atual = atual.direito
        return None

    # -------------------------------------------------------------------------
    # Remoção
    # -------------------------------------------------------------------------
    def remover(self, chave: Any, ref_linha: Optional[int] = None) -> bool:
        """
        4. Remoção de um Registro identificado por uma 'chave'.
        Se for ParChaveRef e ref_linha for especificado, remove apenas a referência da linha.
        Caso as referências fiquem vazias (ou para Registro simples), remove o nó da árvore.
        """
        no_alvo = self.buscar(chave)
        if no_alvo is None:
            return False

        if isinstance(no_alvo.dado, ParChaveRef) and ref_linha is not None:
            no_alvo.dado.remover_ref(ref_linha)
            if len(no_alvo.dado.referencias) > 0:
                return True  # Ainda restam outras referências para essa chave

        # Remoção do nó completo da árvore
        self.raiz = self._remover_recursivo(self.raiz, chave)
        return True

    def _remover_recursivo(self, no: Optional[No], chave: Any) -> Optional[No]:
        if no is None:
            return None

        if chave < no.chave:
            no.esquerdo = self._remover_recursivo(no.esquerdo, chave)
        elif chave > no.chave:
            no.direito = self._remover_recursivo(no.direito, chave)
        else:
            # Encontrou o nó a remover

            # Caso 1 & 2: Nó com zero ou um filho
            if no.esquerdo is None:
                return no.direito
            elif no.direito is None:
                return no.esquerdo

            # Caso 3: Nó com dois filhos
            # Obtém o sucessor em-ordem (menor valor da subárvore direita)
            sucessor = self._min_valor_no(no.direito)
            no.dado = sucessor.dado
            # Remove o sucessor da subárvore direita
            no.direito = self._remover_recursivo(no.direito, sucessor.chave)

        return no

    def _min_valor_no(self, no: No) -> No:
        atual = no
        while atual.esquerdo is not None:
            atual = atual.esquerdo
        return atual

    # -------------------------------------------------------------------------
    # Deleção / Limpeza
    # -------------------------------------------------------------------------
    def limpar(self) -> None:
        """5. Deleção de uma ABB liberando toda a memória/referências."""
        self.raiz = None

    # -------------------------------------------------------------------------
    # Percursos (Traversals)
    # -------------------------------------------------------------------------
    def pre_ordem(self) -> List[Any]:
        """6. Percurso em pré-ordem (Raiz -> Esquerda -> Direita)."""
        resultado = []
        def _visitar(no: Optional[No]):
            if no:
                resultado.append(no.dado)
                _visitar(no.esquerdo)
                _visitar(no.direito)
        _visitar(self.raiz)
        return resultado

    def em_ordem(self) -> List[Any]:
        """7. Percurso em ordem simétrica (Esquerda -> Raiz -> Direita). Retorna ordenado!"""
        resultado = []
        def _visitar(no: Optional[No]):
            if no:
                _visitar(no.esquerdo)
                resultado.append(no.dado)
                _visitar(no.direito)
        _visitar(self.raiz)
        return resultado

    def pos_ordem(self) -> List[Any]:
        """8. Percurso em pós-ordem (Esquerda -> Direita -> Raiz)."""
        resultado = []
        def _visitar(no: Optional[No]):
            if no:
                _visitar(no.esquerdo)
                _visitar(no.direito)
                resultado.append(no.dado)
        _visitar(self.raiz)
        return resultado

    def largura(self) -> List[Any]:
        """9. Percurso em largura (BFS - Breadth First Search por níveis)."""
        resultado = []
        if self.raiz is None:
            return resultado

        fila = deque([self.raiz])
        while fila:
            no = fila.popleft()
            resultado.append(no.dado)
            if no.esquerdo:
                fila.append(no.esquerdo)
            if no.direito:
                fila.append(no.direito)
        return resultado

    def profundidade(self) -> List[Any]:
        """10. Percurso em profundidade (DFS - variante pré-ordem)."""
        return self.pre_ordem()


# =============================================================================
# MÓDULO DE SBD: Sistema de Banco de Dados Simples com Índices baseados em ABB
# =============================================================================

class BancoDeDadosSimples:
    """
    Gerenciador de Banco de Dados baseado em Arquivo de Registros + Índices ABB.
    Atende aos requisitos de SBD da Tarefa 06.
    """

    def __init__(self, caminho_arquivo_dados: str, delimitador: str = ";"):
        self.caminho_dados = caminho_arquivo_dados
        self.delimitador = delimitador
        self.indices: dict[str, ABB] = {}
        
        # Garante a existência do arquivo de dados
        if not os.path.exists(self.caminho_dados):
            with open(self.caminho_dados, "w", encoding="utf-8") as f:
                pass  # cria arquivo vazio

    def criar_indice(self, nome_campo: str) -> None:
        """
        Cria e reconstrói um índice baseado em ABB para um campo específico do registro.
        (Requisito 7: suporta múltiplos índices e campos com valores duplicados).
        """
        abb = ABB()
        if os.path.exists(self.caminho_dados):
            with open(self.caminho_dados, "r", encoding="utf-8") as f:
                for num_linha, linha in enumerate(f):
                    reg = Registro.de_linha_txt(linha, delimitador=self.delimitador)
                    if reg is not None:
                        chave = reg.obter_chave(nome_campo)
                        abb.inserir(ParChaveRef(chave=chave, ref_linha=num_linha))
        self.indices[nome_campo] = abb

    def inserir_registro(self, registro: Registro) -> None:
        """
        Requisito 4.1: Insere no final do arquivo de dados em O(1).
        Atualiza todos os índices ABB associados.
        """
        # 1. Determina o número da linha atual (fim do arquivo)
        with open(self.caminho_dados, "a+", encoding="utf-8") as f:
            f.seek(0, os.SEEK_END)
            pos_inicio = f.tell()
            f.write(registro.para_linha_txt(delimitador=self.delimitador))

        # Descobre o número da linha lendo o número de linhas existentes
        with open(self.caminho_dados, "r", encoding="utf-8") as f:
            num_linha = sum(1 for _ in f) - 1

        # 2. Atualiza os índices ABB
        for campo, abb in self.indices.items():
            chave = registro.obter_chave(campo)
            abb.inserir(ParChaveRef(chave=chave, ref_linha=num_linha))

    def buscar_por_chave(self, chave: Any, campo_indice: str = "cpf") -> List[Registro]:
        """
        Requisito 5: Busca por índice ABB.
        5.1: Se a chave não existir na ABB, nem abre o arquivo de dados.
        5.2: Se existir, recupera o número da linha e lê diretamente a linha do arquivo.
        """
        if campo_indice not in self.indices:
            raise ValueError(f"Índice no campo '{campo_indice}' não foi criado.")

        abb = self.indices[campo_indice]
        no = abb.buscar(chave)

        # Requisito 5.1: Não encontrou na ABB -> retorna lista vazia imediatamente
        if no is None or not isinstance(no.dado, ParChaveRef):
            return []

        # Requisito 5.2: Encontrou na ABB -> recupera as linhas e lê do arquivo
        linhas_alvo = set(no.dado.referencias)
        registros_encontrados = []

        with open(self.caminho_dados, "r", encoding="utf-8") as f:
            for i, linha in enumerate(f):
                if i in linhas_alvo:
                    reg = Registro.de_linha_txt(linha, delimitador=self.delimitador)
                    if reg is not None:
                        registros_encontrados.append(reg)

        return registros_encontrados

    def deletar_registro(self, chave: Any, campo_indice: str = "cpf") -> bool:
        """
        Requisito 4.2: Apaga a chave da ABB e marca a linha como [DELETADO] no arquivo de dados,
        sem alterar a posição (número de linha) dos demais registros.
        """
        if campo_indice not in self.indices:
            return False

        registros = self.buscar_por_chave(chave, campo_indice)
        if not registros:
            return False

        abb = self.indices[campo_indice]
        no = abb.buscar(chave)
        if no is None or not isinstance(no.dado, ParChaveRef):
            return False

        linhas_para_deletar = list(no.dado.referencias)

        # 1. Atualizar arquivo de dados substituindo a linha por marcador [DELETADO]
        lines = []
        with open(self.caminho_dados, "r", encoding="utf-8") as f:
            lines = f.readlines()

        for num_linha in linhas_para_deletar:
            if num_linha < len(lines):
                # Mantém o tamanho/estritura da linha gravando [DELETADO]
                lines[num_linha] = f"[DELETADO]{self.delimitador}0{self.delimitador}0\n"

        with open(self.caminho_dados, "w", encoding="utf-8") as f:
            f.writelines(lines)

        # 2. Remover de todos os índices ABB
        for campo, idx_abb in self.indices.items():
            idx_abb.remover(chave)

        return True

    def gerar_arquivo_ordenado(self, caminho_saida: str, campo_indice: str = "cpf") -> None:
        """
        Requisito 6: Cria uma versão ordenada do arquivo de registros percorrendo a ABB em-ordem.
        """
        if campo_indice not in self.indices:
            raise ValueError(f"Índice '{campo_indice}' não existe.")

        abb = self.indices[campo_indice]
        elementos_em_ordem = abb.em_ordem()

        linhas_ordenadas = []
        with open(self.caminho_dados, "r", encoding="utf-8") as f:
            todas_linhas = f.readlines()

        for elem in elementos_em_ordem:
            if isinstance(elem, ParChaveRef):
                for num_linha in elem.referencias:
                    if num_linha < len(todas_linhas):
                        reg = Registro.de_linha_txt(todas_linhas[num_linha], delimitador=self.delimitador)
                        if reg is not None:
                            linhas_ordenadas.append(reg.para_linha_txt(delimitador=self.delimitador))

        with open(caminho_saida, "w", encoding="utf-8") as f_out:
            f_out.writelines(linhas_ordenadas)


# =============================================================================
# SCRIPT DE DEMONSTRAÇÃO E TESTES
# =============================================================================

def executar_demonstracao():
    print("=" * 70)
    print(" UFRJ - MAE014 - Tarefa 06: Demonstração da ABB e SBD em Python")
    print("=" * 70)

    # 1. Teste da ABB isolada com Objetos Registro
    print("\n--- 1. Teste da Estrutura ABB Isolada ---")
    registros_teste = [
        Registro("11122233344", "Carlos Silva", "1995-05-12"),
        Registro("55566677788", "Ana Souza", "1990-10-25"),
        Registro("22233344455", "Beatriz Lima", "1998-01-30"),
        Registro("88899900011", "Daniel Alves", "1985-12-05")
    ]

    abb_registros = ABB(registros_teste)
    print("Percurso Em-Ordem da ABB (deve imprimir ordenado por CPF):")
    for reg in abb_registros.em_ordem():
        print(f"  -> {reg}")

    print("\nPercurso em Largura (BFS):")
    for reg in abb_registros.largura():
        print(f"  -> {reg}")

    # 2. Teste do Sistema SBD com Arquivos de Dados e Índices ABB
    print("\n--- 2. Teste do Sistema Gerenciador de Banco de Dados (SBD) ---")
    caminho_bd = "banco_dados.txt"
    caminho_bd_ord = "banco_dados_ordenado.txt"

    # Remove arquivo de testes anteriores se existir
    if os.path.exists(caminho_bd):
        os.remove(caminho_bd)

    sbd = BancoDeDadosSimples(caminho_bd)
    sbd.criar_indice("cpf")
    sbd.criar_indice("data_nasc")  # Teste de múltiplos índices!

    print("Inserindo registros no SBD...")
    pessoas = [
        Registro("77711122233", "Fernanda Torres", "1992-04-15"),
        Registro("33344455566", "Gabriel Medina", "1993-12-22"),
        Registro("11100099988", "Helena Rinaldi", "1992-04-15"), # Mesma data de nasc (chave duplicada)
        Registro("99988877766", "Igor Castro", "1980-08-08")
    ]

    for p in pessoas:
        sbd.inserir_registro(p)

    print("\nBusca Rápida por CPF (77711122233):")
    res = sbd.buscar_por_chave("77711122233", campo_indice="cpf")
    for r in res:
        print(f"  [ENCONTRADO] {r}")

    print("\nBusca por Data de Nascimento Duplicada (1992-04-15):")
    res_data = sbd.buscar_por_chave("1992-04-15", campo_indice="data_nasc")
    for r in res_data:
        print(f"  [ENCONTRADO MULTIPLO] {r}")

    print("\nBusca por CPF inexistente (99999999999):")
    res_inex = sbd.buscar_por_chave("99999999999", campo_indice="cpf")
    print(f"  Resultado: {res_inex} (Não abriu o arquivo de dados desnecessariamente!)")

    print("\nGerando arquivo de da1dos ordenado por CPF...")
    sbd.gerar_arquivo_ordenado(caminho_bd_ord, campo_indice="cpf")
    print(f"Arquivo ordenado gerado em: {caminho_bd_ord}")
    with open(caminho_bd_ord, "r", encoding="utf-8") as f:
        print(f.read())

    print("=" * 70)
    print(" Testes concluídos com sucesso!")
    print("=" * 70)


if __name__ == "__main__":
    executar_demonstracao()
