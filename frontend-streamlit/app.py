import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("BACKEND_URL", "http://localhost:8000")

# --- CONFIGURACIÓN ---
st.set_page_config(
    page_title="Bhet Florestería - Admin",
    page_icon="🌿",
    layout="wide"
)

# --- AUTH ---
def get_kpis_sidebar():
    token = st.session_state.get("token")
    if token:
        try:
            resp = requests.get(f"{API}/dashboard/kpis", headers={"Authorization": f"Bearer {token}"})
            if resp.ok:
                return resp.json()
        except: pass
    return None

# --- SIDEBAR PERSONALIZADO ---
with st.sidebar:
    # Logo y Título
    kpis = get_kpis_sidebar()
    pendientes = kpis['pedidos_pendientes'] if kpis else 0
    
    st.markdown(f"""
        <div style='text-align: center; padding: 0.5rem;'>
            <h1 style='font-family: "Poppins", sans-serif; color: #2E7D32; margin-bottom: 0; font-size: 2.5rem;'>Bhet</h1>
            <p style='font-family: "Nunito", sans-serif; color: #666; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 3px; font-weight: 600;'>Florestería Premium</p>
        </div>
    """, unsafe_allow_html=True)
    
    st.image("https://genesistoxical.com/wp-content/uploads/2021/05/Rosa_png_dibujo.png", use_container_width=True, caption="Bhet Signature")
    
    st.divider()
    
    # Métricas Rápidas
    st.markdown("### 📊 Estado Actual")
    if kpis:
        c1, c2 = st.columns(2)
        with c1:
            st.metric("Ventas Hoy", f"S/ {kpis['ventas_dia']:.0f}")
        with c2:
            st.metric("Pendientes", kpis['pedidos_pendientes'])
        st.metric("Productos Activos", kpis['productos_activos'])
    else:
        st.info("Inicia sesión para ver métricas.")

    st.divider()
    
    # Navegación
    st.markdown("### 🧭 Navegación")

# --- DEFINICIÓN DE PÁGINAS ---
dashboard_page = st.Page("pages/dashboard.py", title="Panel Principal", icon="🌿")
reportes_page = st.Page("pages/reportes.py", title="Centro de Reportes", icon="📄")
productos_page = st.Page("pages/productos.py", title="Gestión de Inventario", icon="📦")

pg = st.navigation({
    "Gestión": [dashboard_page, productos_page],
    "Análisis": [reportes_page]
})

# --- EJECUCIÓN ---
pg.run()
