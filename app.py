# app.py
import time
import streamlit as st
from supabase import create_client, Client

st.set_page_config(page_title="DW Audit", page_icon="🔍", layout="wide")

# ------------------------- Constantes -------------------------
LOGIN_PAGE = "pages/00_login.py"  # ajuste se seu arquivo tiver outro nome

# --------------------- Session state base ---------------------
# guardamos tanto o usuário quanto os tokens da sessão
if "user" not in st.session_state:
    st.session_state.user = None
if "sb_session" not in st.session_state:
    st.session_state.sb_session = None  # {"access_token": "...", "refresh_token": "..."}

# --------------------- Supabase client ------------------------
@st.cache_resource
def get_client() -> Client:
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_ANON_KEY"]  # somente a anon key
    return create_client(url, key)

supabase = get_client()

def fetch_profile_name(user_id: str) -> str | None:
    try:
        # usa maybe_single() para não estourar erro se não existir ainda
        res = supabase.table("profiles").select("full_name").eq("id", user_id).maybe_single().execute()
        data = res.data or {}
        name = (data.get("full_name") or "").strip()
        return name or None
    except Exception:
        return None


# Se existirem tokens salvos, reata a sessão no client (relogin silencioso)
if st.session_state.sb_session:
    try:
        supabase.auth.set_session(
            access_token=st.session_state.sb_session.get("access_token", ""),
            refresh_token=st.session_state.sb_session.get("refresh_token", ""),
        )
    except Exception:
        # se der qualquer erro aqui, ignoramos e seguimos sem sessão
        pass

# ------------------ Helpers de autenticação -------------------
def get_current_user():
    # preferimos o cache local para evitar chamadas desnecessárias
    if st.session_state.user:
        return st.session_state.user
    try:
        res = supabase.auth.get_user()
        if res and res.user:
            st.session_state.user = res.user
            return res.user
    except Exception:
        pass
    return None

def go_login():
    # navega para a página de login; se não conseguir, mostra link
    try:
        st.switch_page(LOGIN_PAGE)  # requer Streamlit >= 1.27
    except Exception:
        st.warning("Você precisa fazer login para acessar.")
        try:
            st.page_link(LOGIN_PAGE, label="➡️ Ir para a página de Login")
        except Exception:
            st.write(f"Acesse manualmente: **{LOGIN_PAGE}**")
        st.stop()

def sign_out():
    # encerra sessão no Supabase (tokens/cookies do client)
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    # limpa tudo que guarda autenticação local
    st.session_state.pop("user", None)
    st.session_state.pop("sb_session", None)

    # limpa o cache de recursos (inclui o client supabase)
    st.cache_resource.clear()

    # força novo ciclo → gate detecta ausência de user e manda pro login
    st.rerun()

# ------------------------ Auth gate ---------------------------
user = get_current_user()
if not user:
    go_login()

# -------------------------- UI --------------------------------
display_name = fetch_profile_name(user.id) \
               or (user.user_metadata or {}).get("full_name") \
               or user.email

with st.sidebar:
    st.caption("Sessão")
    st.write(f"👤 **{display_name}**")
    if st.button("Sair", use_container_width=True):
        sign_out()
    st.divider()

st.title("DW Audit — Home")
st.success("Você está autenticado. Bem-vindo! 🚀")

# Exemplos de cards (placeholder do seu dashboard)
c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Tabelas Monitoradas", 12)
with c2:
    st.metric("Inconsistências (hoje)", 4)
with c3:
    st.metric("Última carga", "OK", "há 12 min")
