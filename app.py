# app.py
import streamlit as st
import pandas as pd

# --- Configuração da Página ---
st.set_page_config(
    page_title="Dashboard de Contratos",
    page_icon="📊",
    layout="wide"  # Layout "amplo" para usar toda a tela
)

# --- Barra Lateral de Filtros ---
st.sidebar.header("Filtros")

# <--- MUDANÇA 1: Adiciona o File Uploader ---
# O 'uploader' fica no topo da barra lateral
uploaded_file = st.sidebar.file_uploader(
    "Carregue seu arquivo (CSV ou Excel)", 
    type=["csv", "xlsx"] # Aceita os dois formatos
)

# <--- MUDANÇA 2: O Dashboard SÓ RODA se um arquivo for carregado ---
if uploaded_file is not None:
    
    # --- Carregamento dos Dados (A partir do upload) ---
    # Lógica para ler CSV ou Excel
    try:
        if uploaded_file.name.endswith('.csv'):
            # Tenta ler como CSV com codificação 'latin1'
            df = pd.read_csv(uploaded_file, encoding='latin1')
        elif uploaded_file.name.endswith('.xlsx'):
            # Lê Excel (requer 'openpyxl' no requirements.txt)
            df = pd.read_excel(uploaded_file)
    except Exception as e:
        st.error(f"Erro ao ler o arquivo: {e}")
        st.error("Verifique se a codificação do CSV é 'latin1' ou se o Excel não está corrompido.")
        st.stop() # Para a execução se não conseguir ler
        

    # --- LIMPEZA E PREPARAÇÃO (Vendas) ---
    if 'Vendas' in df.columns:
        try:
            # 1. Garante que é uma string
            vendas_str = df['Vendas'].astype(str)
            
            # 2. (LÓGICA NOVA) Remove separadores de milhar (vírgula)
            vendas_str = vendas_str.str.replace(',', '', regex=False)
            
            # 3. (LÓGICA NOVA) O ponto já é o decimal, não fazemos nada.
            
            # 4. Converte para número. 'coerce' transforma erros (ex: texto) em NaN (Nulo)
            df['Vendas'] = pd.to_numeric(vendas_str, errors='coerce')
            
            # 5. Preenche valores nulos (que falharam) com 0
            df['Vendas'] = df['Vendas'].fillna(0)
            
            # Se chegou até aqui, deu certo
            valor_total_calculado = True
            
        except Exception as e:
            # Se algo muito errado acontecer, avise e marque como falso
            st.warning(f"Não foi possível processar a coluna 'Vendas': {e}")
            valor_total_calculado = False
    else:
        valor_total_calculado = False


    # --- LIMPEZA E PREPARAÇÃO (Datas) ---
    colunas_data = ['Venda', 'Vigência', 'Vencto. ']
    for col in colunas_data:
        if col in df.columns: # Só tenta formatar se a coluna existir
            try:
                df[col] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')
                df[col] = df[col].dt.strftime('%d/%m/%Y').fillna('')
            except Exception:
                pass # Falha silenciosamente se a formatação der errado
    

    # --- Filtros Dinâmicos (baseados nas colunas do arquivo) ---
    # (Adicionados dentro do 'if' para só aparecerem *depois* do upload)
    
    # Filtro por STATUS
    if 'Status' in df.columns:
        status_options = df['Status'].unique()
        status_filter = st.sidebar.multiselect(
            "Filtrar por Status:",
            options=status_options,
            default=status_options
        )
    else:
        st.sidebar.error("Coluna 'Status' não encontrada.")
        st.stop() # Status é crucial, então paramos

    # Filtro por CONSULTOR
    if 'Consultor' in df.columns:
        consultor_options = df['Consultor'].unique()
        corretor_filter = st.sidebar.multiselect(
            "Filtrar por Consultor:",
            options=consultor_options,
            default=consultor_options
        )
    else:
        st.sidebar.error("Coluna 'Consultor' não encontrada.")
        st.stop() # Consultor também é crucial
    

    # --- Aplicando os Filtros ---
    df_filtrado = df[
        (df['Status'].isin(status_filter)) &
        (df['Consultor'].isin(corretor_filter))
    ]


    # --- Título do Dashboard ---
    st.title("📊 Dashboard Interativo de Contratos")
    st.markdown("##") 

    # --- Painel Principal ---
    # --- KPIs (Indicadores-Chave) ---
    st.subheader("Visão Geral")

    total_contratos = df_filtrado.shape[0]
    contratos_pendenciados = df_filtrado[df_filtrado['Status'] == 'Pendenciado'].shape[0]

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Total de Contratos", value=total_contratos)
    with col2:
        if valor_total_calculado:
            st.metric(label="Valor Total (R$)", value=f"{df_filtrado['Vendas'].sum():,.2f}")
        else:
            st.metric(label="Valor Total (R$)", value="N/A")
    with col3:
        st.metric(label="Contratos Pendenciados", value=contratos_pendenciados)

    st.markdown("---") 

    # --- Gráficos ---
    st.subheader("Análises")
    status_counts = df_filtrado['Status'].value_counts()
    st.bar_chart(status_counts, color="#FF4B4B")

    # --- Tabela de Dados ---
    st.subheader("Dados Detalhados")
    
    # Lista de colunas desejadas (ideal)
    colunas_para_exibir = ['Venda', 'Consultor', 'Status', 'Vigência', 'Vencto. ', 'Vendas']
    
    # Lista de colunas que REALMENTE existem no arquivo do cliente
    colunas_reais_no_df = [col for col in colunas_para_exibir if col in df_filtrado.columns]

    if not colunas_reais_no_df:
        st.warning("Nenhuma das colunas especificadas foi encontrada. Exibindo dados brutos.")
        st.dataframe(df_filtrado, height=600, use_container_width=True)
    else:
        # Exibe apenas as colunas que existem
        st.dataframe(df_filtrado[colunas_reais_no_df], height=600, use_container_width=True)

else:
    # <--- MUDANÇA 3: Mensagem inicial antes do upload ---
    st.info("⬅️ Por favor, carregue um arquivo CSV ou Excel na barra lateral para começar.")