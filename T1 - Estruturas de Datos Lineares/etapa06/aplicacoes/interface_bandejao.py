import streamlit as st
from datetime import timedelta
from aplicacoes.fila_bandejao import Bandejao

def bandejao_ui():
    st.header('Fila do bandejão')
    if 'bandejao' not in st.session_state:
        st.session_state.bandejao = Bandejao()
    b = st.session_state.bandejao
    st.caption('Simulação local à sessão; tempo médio de atendimento: 3 minutos.')
    @st.fragment(run_every=1)
    def painel():
        agora = b.relogio()
        previsao = b.previsao_entrada(agora)
        st.metric('Espera antes de entrar (min)', round((previsao-agora).total_seconds()/60,2))
        st.write('Retirada prevista:', previsao.strftime('%H:%M:%S'))
        st.table(b.estimativas(agora)) if b.fila else st.info('Fila vazia')
    painel()
    with st.form('entrada'):
        nome = st.text_input('Nome do usuário')
        if st.form_submit_button('Entrar na fila'):
            try:
                p = b.entrar(nome)
                st.session_state.ultima_senha = p.senha
                st.rerun()
            except ValueError as e:
                st.error(str(e))
    if 'ultima_senha' in st.session_state:
        st.write('Última senha emitida:', st.session_state.ultima_senha)
    if b.fila:
        senha = st.selectbox('Senha para cancelar', [p.senha for p in b.fila])
        if st.button('Cancelar pedido'):
            b.cancelar(senha)
            st.rerun()
        desvio = st.number_input('Simular atraso (+) ou adiantamento (-), em minutos', value=0.0, step=0.5)
        if st.button('Simular entrega com desvio'):
            b.entregar(b.primeiro + timedelta(minutes=desvio))
            st.rerun()
        if st.button('Registrar entrega agora'):
            b.entregar()
            st.rerun()
        if st.button('Registrar ausência do primeiro'):
            b.ausencia()
            st.rerun()
