import streamlit as st
import pandas as pd
import plotly.express as px
import re

# --- CONFIGURAÇÃO SIMPLES ---
st.set_page_config(page_title="ZapAnalytics", layout="wide")

st.title("💬 ZapAnalytics - Versão Web")

# --- PROCESSAMENTO ---
@st.cache_data
def carregar_dados(arquivo):
    if arquivo is None:
        return None
        
    conteudo = arquivo.getvalue().decode("utf-8")
    linhas = conteudo.split('\n')
    
    dados = []
    # Regex flexível para capturar (Data - Autor: Mensagem)
    padrao_msg = r'^(\d{2}/\d{2}/\d{4} \d{2}:\d{2}) - ([^:]+): (.+)$'
    
    for linha in linhas:
        linha = linha.strip()
        match = re.match(padrao_msg, linha)
        if match:
            data_hora, autor, mensagem = match.groups()
            dados.append([data_hora, autor, mensagem])
        elif dados and " - " not in linha:
            # Se não tem traço de data, é continuação da mensagem anterior
            dados[-1][2] += " " + linha

    if not dados:
        return pd.DataFrame()

    df = pd.DataFrame(dados, columns=['Data_Hora', 'Autor', 'Mensagem'])
    df['Data_Hora'] = pd.to_datetime(df['Data_Hora'], format='%d/%m/%Y %H:%M', errors='coerce')
    df = df.dropna()
    df['Data'] = df['Data_Hora'].dt.date
    df['Hora'] = df['Data_Hora'].dt.hour
    return df

# --- INTERFACE ---
arquivo = st.file_uploader("📂 Faça upload do arquivo .txt aqui", type=["txt"])

if arquivo:
    df = carregar_dados(arquivo)
    
    if df is not None and not df.empty:
        # KPIs
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Mensagens", len(df))
        c2.metric("Pessoas", len(df['Autor'].unique()))
        c3.metric("Quem fala mais", df['Autor'].value_counts().idxmax())
        
        # Gráficos
        st.divider()
        col_g1, col_g2 = st.columns(2)
        
        with col_g1:
            st.subheader("Mensagens por Dia")
            diario = df.groupby('Data').count()['Mensagem'].reset_index()
            fig1 = px.line(diario, x='Data', y='Mensagem')
            st.plotly_chart(fig1, use_container_width=True)
            
        with col_g2:
            st.subheader("Quem fala mais?")
            autores = df['Autor'].value_counts().reset_index()
            fig2 = px.bar(autores, x='Autor', y='count')
            st.plotly_chart(fig2, use_container_width=True)

        # Busca
        st.divider()
        busca = st.text_input("🔍 Buscar mensagem:")
        if busca:
            res = df[df['Mensagem'].str.contains(busca, case=False)]
            st.write(f"{len(res)} encontrados:")
            st.dataframe(res[['Data_Hora', 'Autor', 'Mensagem']], use_container_width=True)
    else:
        st.error("Arquivo vazio ou formato não reconhecido.")
else:
    st.info("Aguardando upload...")