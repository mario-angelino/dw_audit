# pages/01_Status.py
import streamlit as st
import pandas as pd
from supabase import create_client

st.set_page_config(page_title="Status", page_icon="🩺", layout="wide")

# --------- Supabase client ---------
@st.cache_resource
def get_client():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_ANON_KEY"])

sb = get_client()

# --------- UI ---------
st.title("🩺 Status do Supabase")

# --- Sessão / usuário ---
st.subheader("Sessão atual")
user = None
try:
    res = sb.auth.get_user()
    if res and res.user:
        user = res.user
        st.success(f"Usuário logado: **{user.email}**")
    else:
        st.warning("Nenhum usuário logado.")
except Exception as e:
    st.error(f"Erro ao consultar usuário: {e}")

# Mostra tokens guardados em st.session_state (se houver)
if "sb_session" in st.session_state and st.session_state.sb_session:
    with st.expander("🔑 Tokens da sessão (debug)"):
        st.json(st.session_state.sb_session)

st.divider()

# --- Consulta de teste ---
st.subheader("Consulta rápida")
st.caption("Digite o nome de uma tabela/view que exista no schema *public*")

tbl = st.text_input("Tabela/View", "vw_spotify_songs")

if st.button("Executar SELECT * LIMIT 5"):
    try:
        data = sb.table(tbl).select("*").limit(5).execute().data
        if data:
            st.success(f"Consulta bem-sucedida — retornou {len(data)} linhas.")
            st.dataframe(pd.DataFrame(data), use_container_width=True)
        else:
            st.info("Consulta ok, mas não retornou linhas.")
    except Exception as e:
        st.error(f"Erro ao consultar {tbl}: {e}")
