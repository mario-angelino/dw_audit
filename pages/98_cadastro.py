# pages/98_cadastro.py
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Cadastro",
    page_icon="📝",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --- Supabase client ---
@st.cache_resource
def get_client():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_ANON_KEY"])

sb = get_client()

# --- UI ---
st.title("📝 Criar conta")
st.caption("Cadastre-se para acessar o DW Audit.")

with st.form("signup", clear_on_submit=False):
    nome = st.text_input("Nome completo")
    email = st.text_input("E-mail")
    pwd = st.text_input("Senha", type="password")
    pwd2 = st.text_input("Confirmar senha", type="password")
    accept = st.checkbox("Concordo com os termos de uso")
    submitted = st.form_submit_button("Cadastrar")

# --- Handlers ---
def valid():
    if not email or "@" not in email:
        st.error("Informe um e-mail válido.")
        return False
    if not pwd or len(pwd) < 6:
        st.error("A senha precisa ter pelo menos 6 caracteres.")
        return False
    if pwd != pwd2:
        st.error("As senhas não coincidem.")
        return False
    if not accept:
        st.error("Você precisa aceitar os termos de uso.")
        return False
    return True

if submitted:
    if valid():
        try:
            # Se o projeto exigir confirmação por e-mail, o usuário precisará clicar no link
            res = sb.auth.sign_up({
                            "email": email,
                            "password": pwd,
                            "options": {"data": { "full_name": nome.strip() }}
                        })
            st.success("Conta criada! Verifique seu e-mail (se for exigida confirmação) e faça login.")
            # Redireciona para a página de login
            try:
                st.switch_page("pages/00_login.py")
            except Exception:
                st.page_link("pages/00_login.py", label="➡️ Ir para Login")
                st.stop()
        except Exception as e:
            st.error(f"Falha no cadastro: {e}")

st.divider()
st.page_link("pages/00_login.py", label="Já tenho conta • Ir para Login")
