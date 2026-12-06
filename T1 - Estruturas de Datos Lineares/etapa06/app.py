import streamlit as st
from aplicacoes.indice_invertido import IndiceInvertido
from aplicacoes.interface_geometrica import editor
from aplicacoes.interface_bandejao import bandejao_ui

def indice_ui():
    st.header('Índice invertido de palavras')
    arquivo = st.file_uploader('Arquivo de texto UTF-8', type=['txt'])
    texto = st.text_area('Ou digite o texto', 'A casa é bonita\nA casa é grande')
    if arquivo is not None:
        try:
            texto = arquivo.getvalue().decode('utf-8-sig')
        except UnicodeDecodeError:
            st.error('O arquivo precisa estar em UTF-8.')
            st.stop()
    indice = IndiceInvertido(texto)
    st.write(f'{len(indice.palavras)} palavras distintas')
    palavra = st.text_input('Palavra para consultar')
    if palavra:
        try:
            st.table([{'Linha': l, 'Posição': p} for l,p in indice.consultar(palavra.strip())])
        except KeyError:
            st.info('Palavra não encontrada.')

st.title("T1 — Estruturas de Dados Lineares")
modulo = st.sidebar.radio("Módulo", ["Índice invertido", "Editor geométrico", "Fila do bandejão"])
if modulo == "Índice invertido":
    indice_ui()
elif modulo == "Editor geométrico":
    editor()
else:
    bandejao_ui()
