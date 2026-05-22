import streamlit as st
import os
import pandas as pd
from datetime import datetime

# iniciais
st.title("Sistema da Contabilidade")
st.write("Bem-vindo! Faça login e envie seus documentos.")

# cliente ou contador
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_type = None  # 'cliente' ou 'contador'
    st.session_state.username = None

# pastas organizadas
def create_user_folder(username, doc_type):
    folder = os.path.join("uploads", username, doc_type)
    os.makedirs(folder, exist_ok=True)
    return folder

# salvar metadados em CSV
def save_metadata(username, doc_type, file_name):
    metadata = {
        'username': username,
        'doc_type': doc_type,
        'file_name': file_name,
        'upload_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        'status': 'Pendente'
    }
    df = pd.DataFrame([metadata])
    csv_file = "uploads/metadata.csv"
    if os.path.exists(csv_file):
        df_existing = pd.read_csv(csv_file)
        df = pd.concat([df_existing, df], ignore_index=True)
    df.to_csv(csv_file, index=False)

# atualizar status no CSV
def update_status(index, new_status):
    csv_file = "uploads/metadata.csv"
    if os.path.exists(csv_file):
        df = pd.read_csv(csv_file)
        df.at[index, 'status'] = new_status
        df.to_csv(csv_file, index=False)

# Tela de login
if not st.session_state.logged_in:
    username = st.text_input("Usuário")
    password = st.text_input("Senha", type="password")
    user_type = st.selectbox("Você é:", ["Cliente", "Contador"])
    if st.button("Login"):
        if user_type == "Contador" and password != "contador123":
            st.error("Senha incorreta para contador!")
        else:
            st.session_state.logged_in = True
            st.session_state.user_type = user_type.lower()
            st.session_state.username = username
            st.rerun()
else:
    st.success(f"Logado como {st.session_state.user_type}: {st.session_state.username}")

    # Interface do Cliente
    if st.session_state.user_type == "cliente":
        st.header("Envio de Documentos")

        # Seção 1: Escrituração Contábil
        st.subheader("Escrituração Contábil")
        st.write("Selecione o tipo de documento e faça o upload:")
        doc_types = [
            "Contratos Bancários", "Constituição de Empresa", "Seguros",
            "Contrato de Aluguel", "Outros Contratos", "Notas Fiscais de Compra",
            "Notas Fiscais de Venda"
        ]
        selected_doc_type = st.selectbox("Tipo de Documento", doc_types, key="esc_doc")
        uploaded_files_esc = st.file_uploader("Envie arquivos", accept_multiple_files=True, type=['pdf', 'jpg', 'png', 'xlsx'], key="esc_upload")
        if uploaded_files_esc:
            folder = create_user_folder(st.session_state.username, selected_doc_type.replace(" ", "_"))
            for file in uploaded_files_esc:
                file_path = os.path.join(folder, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                save_metadata(st.session_state.username, selected_doc_type, file.name)
            st.success(f"{len(uploaded_files_esc)} arquivos enviados para {selected_doc_type}!")

        # Folha de Pagamento
        st.subheader("Folha de Pagamento")
        st.write("Envie pontos de horário dos funcionários:")
        uploaded_files_folha = st.file_uploader("Envie arquivos", accept_multiple_files=True, type=['pdf', 'jpg', 'png', 'xlsx'], key="folha_upload")
        if uploaded_files_folha:
            folder = create_user_folder(st.session_state.username, "Pontos_de_Horario")
            for file in uploaded_files_folha:
                file_path = os.path.join(folder, file.name)
                with open(file_path, "wb") as f:
                    f.write(file.getbuffer())
                save_metadata(st.session_state.username, "Pontos de Horário", file.name)
            st.success(f"{len(uploaded_files_folha)} arquivos enviados para Pontos de Horário!")

        # Cálculo de Orçamento
        st.subheader("Orçamento Estimado")
        faturamento = st.number_input("Faturamento médio da empresa (R$)", min_value=0.0, value=0.0)
        num_notas = st.number_input("Número de notas fiscais extras", min_value=0, value=0)
        if st.button("Calcular Orçamento"):
            base = 1500
            extra = num_notas * 50
            orcamento = base + extra
            st.info(f"Orçamento estimado: R${orcamento:.2f}")

    # Interface do Contador
    elif st.session_state.user_type == "contador":
        st.header("Painel do Contador")
        st.write("Documentos enviados pelos clientes:")
        csv_file = "uploads/metadata.csv"
        if os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
            # Filtros
            st.subheader("Filtros")
            cliente_filtro = st.selectbox("Filtrar por cliente", ["Todos"] + list(df['username'].unique()))
            doc_filtro = st.selectbox("Filtrar por tipo de documento", ["Todos"] + list(df['doc_type'].unique()))
            filtered_df = df
            if cliente_filtro != "Todos":
                filtered_df = filtered_df[filtered_df['username'] == cliente_filtro]
            if doc_filtro != "Todos":
                filtered_df = filtered_df[filtered_df['doc_type'] == doc_filtro]
            
            # Tabela com downloads e status
            st.write("Lista de Documentos")
            for index, row in filtered_df.iterrows():
                file_path = os.path.join("uploads", row['username'], row['doc_type'].replace(" ", "_"), row['file_name'])
                col1, col2, col3 = st.columns([3, 1, 1])
                with col1:
                    st.write(f"{row['username']} - {row['doc_type']} - {row['file_name']} ({row['upload_date']})")
                    if os.path.exists(file_path):
                        with open(file_path, "rb") as f:
                            st.download_button(
                                label="Baixar",
                                data=f,
                                file_name=row['file_name'],
                                mime="application/octet-stream",
                                key=f"download_{index}"  # <-- chave única para cada botão
                            )
                        if row['file_name'].lower().endswith(('.jpg', '.png')):
                            st.image(file_path, caption="Pré-visualização", width=200)
                with col2:
                    status = st.selectbox("Status", ["Pendente", "Processado"], index=0 if row['status'] == "Pendente" else 1, key=f"status_{index}")
                    if status != row['status']:
                        update_status(index, status)
                with col3:
                    st.write(f"Status: {row['status']}")
        else:
            st.warning("Nenhum documento enviado ainda.")

    # Botão de logout
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_type = None
        st.session_state.username = None
        st.rerun()
