# Registro inicial de IA

Data: 06/12/2026.

Prompt do usuário: “Vamos desenvolver em python. Façamos o trabalho conforme o seu cronograma. Me faça perguntas sempre que for necessário”.

Preferências posteriores: Python intermediário, Tkinter, código comentado e explicação objetiva, entrega em 06/12/2026.

Código inicial gerado: estruturas/estrutura_linear.py. Preservar esta versão em um commit antes de refatorar.

Revisão inicial: Bubble Sort com acesso indexado pode custar O(n³) em listas encadeadas. Proposta: percorrer nós diretamente, mantendo troca adjacente, para O(n²). Ainda não implementada nem comparada.

Testes: python -m pytest -q — 6 aprovados em 0,06 s no ambiente da IA. Classe auxiliar usa lista nativa apenas para testes. Não constitui validação das futuras listas encadeadas.

## Etapa 03
Solicitação: prosseguir com a implementação na branch desenvolvimento-t1, usando Python e Streamlit.
Código inicial da etapa 02 preservado em estrutura_linear.py. A ordenação indexada tem custo cúbico no pior caso. A ListaSimples sobrescreve a ordenação com percurso direto dos nós, custo quadrático. Os testes comparam as duas versões e verificam ausência de acesso indexado na versão otimizada. A transferência de listas é destrutiva para a origem. Revisão humana e validação da interface ainda pendentes.

## Etapa 04
Prompt: “Prossiga com a etapa 04 — lista duplamente encadeada e editor geométrico, integrando com a aplicação existente.”
Decisões: circularidade com iteração limitada pelo tamanho; validação de interseções antes de confirmar alterações; concatenação testa as duas orientações; escala em relação à origem. Validação geométrica O(n²), armazenamento O(n), comprimento O(n). Pytest: 22 passed. Interface ainda requer validação no Codespaces.

## Etapa 05
Solicitação: "Vamos continuar com as próximas etapas. Posteriormente precisaremos revisar os códigos para verificar se todas as solicitações do trabalho foram atendidas".
Decisões da IA: fila baseada na lista dupla; relógio injetável; média fixa de três minutos; atualização por fragmento Streamlit; estado por sessão. Código bruto desta iteração: estruturas/queue.py, estruturas/deque.py, aplicacoes/fila_bandejao.py e aplicacoes/interface_bandejao.py. Revisão humana e auditoria integral pendentes.

## Etapa 06
Prompt: “Prossiga com a etapa 06. Faça uma auditoria rigorosa de todos os códigos, confrontando cada requisito do PDF original do professor com a implementação, identifique as falhas, refatore o código e execute os testes.”
Código bruto anterior: etapa05.zip (preservar no histórico). Novos testes revelaram índices e capacidade fracionários, acessos desnecessários aos extremos, remoção silenciosa de vértice e ausência de edição de subsequência. Correções: validação de tipos, acesso direto a extremos, normalização de fechamento somente na criação, editar_intervalo e botão de entrega real. Evidências em testes_antes.txt e testes_depois.txt. Revisão humana pendente.
