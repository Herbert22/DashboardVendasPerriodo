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
        
    # --- MAPEAMENTO DE EQUIPES (AÇÃO NECESSÁRIA) ---
    # O nome do consultor deve ser IDÊNTICO ao que está na planilha.
    team_map = {
        "Ana Carolina Lacerda Dos Santos": "ANA CAROL",
        "Beatriz Pereira Dos Santos": "ANA CAROL",
        "Nathaly Isabelly Da Silva": "ANA CAROL",
        "Ana Sofia Vieira Da Silva": "GABRIELLY",
        "Gabrielly Monteiro Emilio": "GABRIELLY",
        "Laura Beatriz Barros Lima": "GABRIELLY",
        "Larissa Dos Anjos Ferreira Calais,": "LARISSA",
        "Ludmila Fernandes Alves": "LARISSA",
        "Anna Luiza Dos Santos Souza": "LARISSA",
        "Rayssa Rakelly Rodrgues Portas": "LARISSA",
        "Marcos Vinicius Dias Leandro": "MARCOS",
        "João Vitor Fernandes": "MARCOS",
        "Amandha Cristina Da Silva Gonçalves": "MARCOS",
        "Ana Luiza De Oliveira": "MARCOS",
        "Sara Elizabeth Silva De Azevedo": "SARA",
        "Lucas Marinho Da Silva": "SARA",
        "Lisa Vitória Dos Santos Barbosa": "SARA",
        "Thayna Ferreira Da Silva": "THAYNA",
        "Glória Stephany Pereira Da Silva": "THAYNA",
        "Laysla Silva Santos De Oliveira": "THAYNA",
        "Ana Beatriz Gonçalves De Carvalho": "THAYNA",
        # ... adicione todos os outros consultores
    }
    
    # Esta linha cria a nova coluna 'Equipe' no DataFrame
    if 'Consultor' in df.columns:
        df['Equipe'] = df['Consultor'].map(team_map).fillna("Sem Equipe")
    else:
        st.error("Coluna 'Consultor' não encontrada para criar o mapa de equipes.")
        st.stop()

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
        if col in df.columns:
            try:
                # 1. CRIA UMA NOVA COLUNA de datetime real (para filtros)
                #    Ex: 'Vigência_dt'
                df[col + '_dt'] = pd.to_datetime(df[col], dayfirst=True, errors='coerce')
                
                # 2. FORMATA A COLUNA ORIGINAL como texto (para exibição)
                df[col] = df[col + '_dt'].dt.strftime('%d/%m/%Y').fillna('')
            except Exception as e:
                st.warning(f"Erro ao processar coluna de data '{col}': {e}")
                pass
    

    # --- Filtros Dinâmicos (baseados nas colunas do arquivo) ---
    # (Adicionados dentro do 'if' para só aparecerem *depois* do upload)

    # --- Filtro de Equipe ---
    if 'Equipe' in df.columns:
        equipe_options = df['Equipe'].unique()
        equipe_filter = st.sidebar.multiselect(
            "Filtrar por Equipe:",
            options=equipe_options,
            default=equipe_options
        )
    else:
        st.sidebar.warning("Coluna 'Equipe' não criada.")
        # Cria um filtro vazio para não quebrar a lógica abaixo
        equipe_filter = df['Consultor'].unique() # Um truque para "selecionar tudo"
    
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
    
    # --- Filtro de Data (Vigência) ---
    if 'Vigência_dt' in df.columns:
        st.sidebar.markdown("---")
        st.sidebar.header("Filtro por Período (Vigência)")
        
        datas_validas_vig = df['Vigência_dt'].dropna()
        
        if not datas_validas_vig.empty:
            min_date_vig = datas_validas_vig.min().date()
            max_date_vig = datas_validas_vig.max().date()

            start_date_vig = st.sidebar.date_input(
                "Data Inicial (Vigência)", # <--- Label única
                value=min_date_vig,
                min_value=min_date_vig,
                max_value=max_date_vig,
                format="DD/MM/YYYY",
                key="start_vig" # <--- Chave única
            )
            end_date_vig = st.sidebar.date_input(
                "Data Final (Vigência)", # <--- Label única
                value=max_date_vig,
                min_value=start_date_vig,
                max_value=max_date_vig,
                format="DD/MM/YYYY",
                key="end_vig" # <--- Chave única
            )
        else:
            st.sidebar.info("Não há datas válidas de 'Vigência' para filtrar.")
            start_date_vig = pd.to_datetime("2000-01-01").date()
            end_date_vig = pd.to_datetime("2100-01-01").date()
    else:
        start_date_vig = pd.to_datetime("2000-01-01").date()
        end_date_vig = pd.to_datetime("2100-01-01").date()

    # --- NOVO FILTRO DE DATA (Venda) ---
    if 'Venda_dt' in df.columns:
        st.sidebar.markdown("---")
        st.sidebar.header("Filtro por Período (Venda)")
        
        datas_validas_venda = df['Venda_dt'].dropna()
        
        if not datas_validas_venda.empty:
            min_date_venda = datas_validas_venda.min().date()
            max_date_venda = datas_validas_venda.max().date()

            start_date_venda = st.sidebar.date_input(
                "Data Inicial (Venda)", # <--- Label única
                value=min_date_venda,
                min_value=min_date_venda,
                max_value=max_date_venda,
                format="DD/MM/YYYY",
                key="start_venda" # <--- Chave única
            )
            end_date_venda = st.sidebar.date_input(
                "Data Final (Venda)", # <--- Label única
                value=max_date_venda,
                min_value=start_date_venda,
                max_value=max_date_venda,
                format="DD/MM/YYYY",
                key="end_venda" # <--- Chave única
            )
        else:
            st.sidebar.info("Não há datas válidas de 'Venda' para filtrar.")
            start_date_venda = pd.to_datetime("2000-01-01").date()
            end_date_venda = pd.to_datetime("2100-01-01").date()
    else:
        start_date_venda = pd.to_datetime("2000-01-01").date()
        end_date_venda = pd.to_datetime("2100-01-01").date()

    # --- Aplicando os Filtros ---
    
    # Converte os 'date' do filtro para 'datetime' para uma comparação segura
    # (Define o início do dia para 'start' e fim do dia para 'end')
    # start_datetime = pd.to_datetime(start_date)
    # end_datetime = pd.to_datetime(end_date).replace(hour=23, minute=59, second=59)
    
    # Converte as 'date' do filtro (Vigência)
    start_datetime_vig = pd.to_datetime(start_date_vig)
    end_datetime_vig = pd.to_datetime(end_date_vig).replace(hour=23, minute=59, second=59)

    # Converte as 'date' do filtro (Venda)
    start_datetime_venda = pd.to_datetime(start_date_venda)
    end_datetime_venda = pd.to_datetime(end_date_venda).replace(hour=23, minute=59, second=59)

    df_filtrado = df[
        (df['Status'].isin(status_filter)) &
        (df['Consultor'].isin(corretor_filter)) &
        (df['Equipe'].isin(equipe_filter)) & # <-- FILTRO DE EQUIPE APLICADO
        
        # Filtro de Vigência
        (df['Vigência_dt'].notna()) &
        (df['Vigência_dt'] >= start_datetime_vig) &
        (df['Vigência_dt'] <= end_datetime_vig) &

        # Filtro de Venda
        (df['Venda_dt'].notna()) & # <-- FILTRO DE VENDA APLICADO
        (df['Venda_dt'] >= start_datetime_venda) & # <-- FILTRO DE VENDA APLICADO
        (df['Venda_dt'] <= end_datetime_venda) # <-- FILTRO DE VENDA APLICADO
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
    
    # Divide a seção de gráficos em duas colunas
    col_graf1, col_graf2 = st.columns(2) 
    
    with col_graf1:
        st.markdown("#### Contratos por Status")
        status_counts = df_filtrado['Status'].value_counts()
        st.bar_chart(status_counts, color="#FF4B4B")
    
    with col_graf2:
        st.markdown("#### Vendas por Equipe")
        if 'Equipe' in df_filtrado.columns and valor_total_calculado:
            # Agrupa por equipe e soma as vendas
            vendas_por_equipe = df_filtrado.groupby('Equipe')['Vendas'].sum().sort_values(ascending=False)
            st.bar_chart(vendas_por_equipe)
        else:
            st.info("Gráfico de equipes aparecerá aqui.")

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