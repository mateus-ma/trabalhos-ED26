import streamlit as st
import plotly.graph_objects as go
from .editor_geometrico import Figura, ler_figuras
from estruturas.lista_dupla import ListaDupla

def editor():
    st.header('Editor geométrico')
    if 'figuras' not in st.session_state: st.session_state.figuras=ListaDupla()
    figuras=st.session_state.figuras
    with st.expander('Criar ou importar figura', expanded=not len(figuras)):
        nome=st.text_input('Nome','Figura')
        fechada=st.checkbox('Fechada',True)
        arquivo=st.file_uploader('TXT ou CSV',type=['txt','csv'])
        texto=st.text_area('Coordenadas (x,y), uma por linha; linha vazia separa figuras','0,0\n2,0\n2,2\n0,2')
        if st.button('Criar'):
            try:
                blocos=ler_figuras(arquivo.getvalue().decode('utf-8-sig') if arquivo else texto)
                novas=[Figura(nome if len(blocos)==1 else f'{nome} {i+1}',p,fechada) for i,p in enumerate(blocos)]
                figuras.carregar(novas); st.success('Figuras criadas')
            except (ValueError,UnicodeError) as e: st.error(str(e))
    if not len(figuras): return
    graf=go.Figure()
    for f in figuras:
        p=list(f.vertices); p=p+[p[0]] if f.fechada else p
        graf.add_scatter(x=[x for x,y in p],y=[y for x,y in p],mode='lines+markers+text',text=[str(i) for i in range(len(f.vertices))]+([''] if f.fechada else []),name=f.nome,textposition='top center')
    graf.update_yaxes(scaleanchor='x',scaleratio=1)
    st.plotly_chart(graf,use_container_width=True)
    i=st.selectbox('Figura selecionada',range(len(figuras)),format_func=lambda i:f'{i}: {figuras[i].nome}')
    f=figuras[i]; n=len(f.vertices)
    st.metric('Perímetro' if f.fechada else 'Comprimento',f'{f.comprimento():.4f}')
    st.table([{'Vértice':i,'X':x,'Y':y} for i,(x,y) in enumerate(f.vertices)])
    op=st.selectbox('Operação',['Editar vértice','Editar subsequência','Transladar','Escalar','Concatenar','Sweep','Excluir'])
    try:
        if op=='Editar vértice':
            k=st.number_input('Índice',0,n-1,0); x,y=f.vertices[k]
            x=st.number_input('X',value=x); y=st.number_input('Y',value=y)
            if st.button('Aplicar'): f.editar(k,(x,y)); st.rerun()
        elif op=='Editar subsequência':
            a=st.number_input('Primeiro vértice',0,n-1,0)
            texto=st.text_area('Novas coordenadas consecutivas (x,y)', '\n'.join(f'{x},{y}' for x,y in list(f.vertices)[a:]))
            if st.button('Aplicar'):
                blocos=ler_figuras(texto)
                if len(blocos)!=1: raise ValueError('Informe uma única sequência')
                f.editar_intervalo(a,blocos[0]); st.rerun()
        elif op in ('Transladar','Escalar'):
            a=st.number_input('Primeiro vértice',0,n-1,0); b=st.number_input('Último vértice',a,n-1,n-1)
            if op=='Transladar':
                dx=st.number_input('dx',value=0.0); dy=st.number_input('dy',value=0.0)
                if st.button('Aplicar'): f.transladar(dx,dy,a,b); st.rerun()
            else:
                fator=st.number_input('Fator (centro na origem)',value=1.0)
                if st.button('Aplicar'): f.escalar(fator,a,b); st.rerun()
        elif op=='Concatenar':
            outros=[j for j in range(len(figuras)) if j!=i]
            if not outros: st.info('Crie outra figura fechada.'); return
            j=st.selectbox('Outra figura',outros,format_func=lambda j:figuras[j].nome)
            a=st.number_input('Lado inicial da primeira',0,n-1,0); b=st.number_input('Lado inicial da segunda',0,len(figuras[j].vertices)-1,0)
            if st.button('Aplicar'): figuras.inserir_fim(f.concatenar(figuras[j],a,b,'Concatenação')); st.rerun()
        elif op=='Sweep':
            a=st.number_input('Lado inicial',0,n-1-int(not f.fechada),0)
            t=st.text_area('Trajetória (x,y)','0,0\n0,-1')
            if st.button('Aplicar'): f.sweep(a,ler_figuras(t)[0]); st.rerun()
        elif st.button('Confirmar exclusão'): figuras.remover(i); st.rerun()
    except (ValueError,IndexError) as e: st.error(str(e))
