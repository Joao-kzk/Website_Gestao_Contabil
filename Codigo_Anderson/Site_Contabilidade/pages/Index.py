import streamlit as st

pg = st.navigation([
    st.page('page/home.py', title='ágina Inicial'),
    st.page('page/Sobre.py', title='Sobre Nós'),
])

pg.run()