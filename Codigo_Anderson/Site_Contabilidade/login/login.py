import streamlit as st

st.title("Login")

usuario = st.text_input("Usuário")
senha = st.text_input("Senha", type="password")

if st.button("Entrar"):

    if usuario == "anderson" and senha == "and123":
        st.success("Login realizado com sucesso")
        st.write("Bem-vindo Anderson")

    elif usuario == "marcela" and senha == "mar123":
        st.success("Login realizado com sucesso")
        st.write("Bem-vinda Marcela")

    else:
        st.error("Usuário ou senha incorretos")