import streamlit as st
import requests
import os
import pandas as pd
from datetime import datetime, date, timedelta
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("BACKEND_URL", "http://localhost:8000")

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Bhet Florestería - Reportes", layout="wide")

# --- ESTILOS CSS ---
st.markdown("""
    <style>
    .report-card {
        background: white;
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        margin-bottom: 2rem;
    }
    .stButton>button {
        width: 100%;
        background-color: #2E7D32;
        color: white;
        border-radius: 8px;
        height: 3rem;
        font-weight: 600;
    }
    </style>
    """, unsafe_allow_html=True)

# --- AUTH ---
def get_token():
    if "token" not in st.session_state:
        try:
            resp = requests.post(f"{API}/usuarios/login", json={
                "email": os.getenv("ADMIN_EMAIL", "admin@floreria.com"),
                "password": os.getenv("ADMIN_PASSWORD", "admin123")
            })
            if resp.ok:
                st.session_state.token = resp.json()["access_token"]
        except: pass
    return st.session_state.get("token")

token = get_token()
if not token: st.stop()
headers = {"Authorization": f"Bearer {token}"}

# --- HEADER ---
st.title("📄 Centro de Reportes Avanzados")
st.write("Genera y descarga informes detallados de la operación y gestión del negocio.")

# --- TABS ---
tab_op, tab_gest = st.tabs(["📊 Reporte Operacional", "📈 Reporte de Gestión"])

with tab_op:
    st.markdown("<div class='report-card'>", unsafe_allow_html=True)
    st.subheader("Configuración del Reporte Operacional")
    st.info("Este reporte incluye el detalle de todos los pedidos, productos vendidos y estados de entrega.")
    
    col1, col2 = st.columns(2)
    with col1:
        f_inicio = st.date_input("Fecha Inicio", value=date.today() - timedelta(days=30))
    with col2:
        f_fin = st.date_input("Fecha Fin", value=date.today())
    
    st.write("---")
    st.write("**Filtros Adicionales**")
    c3, c4 = st.columns(2)
    with c3:
        st.multiselect("Categorías", ["Rosas", "Girasoles", "Arreglos", "Plantas", "Accesorios"])
    with c4:
        st.selectbox("Estado del Pedido", ["Todos", "Pendiente", "Completado", "Cancelado"])

    if st.button("📥 Descargar Reporte Operacional (PDF)"):
        with st.spinner("Generando PDF..."):
            try:
                resp = requests.post(
                    f"{API}/reportes/operacional",
                    headers=headers,
                    json={"fecha_inicio": str(f_inicio), "fecha_fin": str(f_fin)}
                )
                if resp.ok:
                    st.download_button(
                        label="Click para guardar PDF",
                        data=resp.content,
                        file_name=f"reporte_operacional_{f_inicio}_{f_fin}.pdf",
                        mime="application/pdf"
                    )
                    st.success("✅ Reporte enviado al departamento de compras.")
                else:
                    st.error("Error al generar el reporte en el servidor.")
            except Exception as e:
                st.error(f"Error de conexión: {e}")
    st.markdown("</div>", unsafe_allow_html=True)

with tab_gest:
    st.markdown("<div class='report-card'>", unsafe_allow_html=True)
    st.subheader("Configuración del Reporte de Gestión")
    st.info("Reporte ejecutivo con KPIs de rentabilidad, ticket promedio y rotación de inventario.")
    
    periodo = st.selectbox("Período de Análisis", ["Últimos 30 días", "Últimos 90 días", "Año actual", "Histórico completo"])
    
    st.write("---")
    st.write("**Métricas a incluir**")
    incluir_rent = st.checkbox("Análisis de Rentabilidad por Producto", value=True)
    incluir_tendencias = st.checkbox("Visualización de Tendencias (Gráficos)", value=True)
    incluir_operativo = st.checkbox("Resumen Operativo (Bajo Stock / Pedidos)", value=True)

    if st.button("📥 Descargar Reporte de Gestión (PDF)"):
        with st.spinner("Compilando indicadores..."):
            try:
                payload = {
                    "incluir_rentabilidad": incluir_rent,
                    "incluir_pareto": incluir_tendencias,
                    "incluir_comparativa": incluir_operativo
                }
                resp = requests.post(f"{API}/reportes/gestion", headers=headers, json=payload)
                if resp.ok:
                    st.download_button(
                        label="Click para guardar PDF",
                        data=resp.content,
                        file_name=f"reporte_gestion_{date.today()}.pdf",
                        mime="application/pdf"
                    )
                    st.success("✅ Reporte enviado al departamento de compras.")
                else:
                    error_detail = resp.json().get('detail', 'Error desconocido')
                    st.error(f"Error al generar el reporte de gestión: {error_detail}")
            except Exception as e:
                st.error(f"Error de conexión: {e}")
    st.markdown("</div>", unsafe_allow_html=True)
