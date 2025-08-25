# pages/00_login.py
import streamlit as st
from supabase import create_client

st.set_page_config(
    page_title="Login",
    page_icon="🔐",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# --------- Supabase client ---------
@st.cache_resource
def get_client():
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_ANON_KEY"])

sb = get_client()

# --------- Session base ---------
if "user" not in st.session_state:
    st.session_state.user = None
if "sb_session" not in st.session_state:
    st.session_state.sb_session = None  # {"access_token": "...", "refresh_token": "..."}

# Se já tiver sessão válida, vai direto pra Home
try:
    cur = sb.auth.get_user()
    if cur and cur.user:
        st.session_state.user = cur.user
        st.switch_page("app.py")
except Exception:
    pass

# --------- UI ---------
st.title("🔐 Entrar")
st.caption("Acesse sua conta para usar o DW Audit.")

with st.form("login", clear_on_submit=False):
    email = st.text_input("E-mail")
    password = st.text_input("Senha", type="password")
    submitted = st.form_submit_button("Entrar")

if submitted:
    if not email or "@" not in email:
        st.error("Informe um e-mail válido.")
    elif not password:
        st.error("Digite sua senha.")
    else:
        try:
            res = sb.auth.sign_in_with_password({"email": email, "password": password})
            # guarda o usuário
            st.session_state.user = res.user
            # guarda os tokens da sessão (usados pelo app.py para reatar sessão)
            if res.session:
                st.session_state.sb_session = {
                    "access_token": res.session.access_token,
                    "refresh_token": res.session.refresh_token,
                }
            st.cache_data.clear()
            st.success("Login realizado!")
            st.switch_page("app.py")
        except Exception as e:
            st.error(f"Falha no login: {e}")

st.divider()

# --------- Reset de senha (opcional) ---------
with st.expander("Esqueci minha senha"):
    reset_email = st.text_input("E-mail para recuperação", key="reset_email")
    if st.button("Enviar link de recuperação"):
        if not reset_email or "@" not in reset_email:
            st.error("Informe um e-mail válido.")
        else:
            try:
                # Se quiser definir uma URL de retorno, passe {"redirect_to": "https://..."}
                sb.auth.reset_password_for_email(reset_email)
                st.success("Se o e-mail existir, você receberá instruções para redefinir a senha.")
            except Exception as e:
                st.error(f"Não foi possível enviar o e-mail de recuperação: {e}")

st.page_link("pages/98_cadastro.py", label="Ainda não tenho conta • Cadastre-se")
