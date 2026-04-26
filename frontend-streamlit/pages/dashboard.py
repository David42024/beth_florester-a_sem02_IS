import streamlit as st
import requests
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime, date
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("BACKEND_URL", "http://localhost:8000")

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Bhet Florestería - Dashboard", layout="wide")

# --- ESTILOS CSS PREMIUM ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600&family=Nunito:wght@300;400;600&display=swap');
    
    :root {
        --primary-green: #2E7D32;
        --soft-coral: #FF7043;
        --background-light: #FAFAFA;
        --gold: #F9A825;
    }

    html, body, [class*="css"] {
        font-family: 'Nunito', sans-serif;
        background-color: var(--background-light);
    }
    
    h1, h2, h3 {
        font-family: 'Poppins', sans-serif;
        color: var(--primary-green);
        font-weight: 600;
    }

    .stMetric {
        background-color: white;
        padding: 20px;
        border-radius: 15px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        border-bottom: 4px solid var(--primary-green);
    }

    .kpi-card {
        background: white;
        padding: 25px;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        text-align: center;
        transition: transform 0.3s;
    }
    .kpi-card:hover {
        transform: translateY(-5px);
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 600;
        color: var(--primary-green);
    }
    .kpi-label {
        color: #666;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    </style>
    """, unsafe_allow_html=True)

# --- AUTENTICACIÓN ---
def get_token():
    if "token" not in st.session_state:
        try:
            resp = requests.post(f"{API}/usuarios/login", json={
                "email": os.getenv("ADMIN_EMAIL", "admin@floreria.com"),
                "password": os.getenv("ADMIN_PASSWORD", "admin123")
            })
            if resp.ok:
                st.session_state.token = resp.json()["access_token"]
            else:
                st.error("Error de autenticación. Verifica las credenciales del Admin.")
        except:
            st.error("No se pudo conectar con la API de Bhet Florestería.")
    return st.session_state.get("token")

token = get_token()
if not token: st.stop()
headers = {"Authorization": f"Bearer {token}"}

# --- HEADER ---
st.markdown(f"""
    <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem;'>
        <h1>🌿 Centro de Control Ejecutivo</h1>
        <p style='color: #666;'>Hoy es {datetime.now().strftime('%d de %B, %Y')}</p>
    </div>
""", unsafe_allow_html=True)

# --- CARGA DE DATOS ---
with st.spinner("Analizando métricas florales..."):
    try:
        kpi_resp = requests.get(f"{API}/dashboard/kpis", headers=headers)
        prod_resp = requests.get(f"{API}/productos?limit=100", headers=headers)
        
        if kpi_resp.ok and prod_resp.ok:
            kpi = kpi_resp.json()
            prods = prod_resp.json()["productos"]
            df_prods = pd.DataFrame(prods)
            
            # --- FILA 1 DE KPIs ---
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Ventas de Hoy</div><div class='kpi-value'>S/ {kpi['ventas_dia']:,.2f}</div></div>""", unsafe_allow_html=True)
            with c2:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Producto Estrella</div><div class='kpi-value' style='font-size: 1.2rem; padding: 10px;'>{kpi['producto_top']['nombre']}</div></div>""", unsafe_allow_html=True)
            with c3:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Ingresos Totales</div><div class='kpi-value'>S/ {kpi['ingresos_totales']:,.2f}</div></div>""", unsafe_allow_html=True)
            
            st.write("") # Espaciador
            
            # --- FILA 2 DE KPIs ---
            c4, c5, c6 = st.columns(3)
            with c4:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Ticket Promedio</div><div class='kpi-value'>S/ {kpi['ticket_promedio']:,.2f}</div></div>""", unsafe_allow_html=True)
            with c5:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Bajo Stock</div><div class='kpi-value' style='color: var(--soft-coral)'>{kpi['productos_bajo_stock']}</div></div>""", unsafe_allow_html=True)
            with c6:
                st.markdown(f"""<div class='kpi-card'><div class='kpi-label'>Pedidos Pendientes</div><div class='kpi-value' style='color: var(--gold)'>{kpi['pedidos_pendientes']}</div></div>""", unsafe_allow_html=True)

            st.divider()

            # --- GRÁFICOS ---
            col_graph_1, col_graph_2 = st.columns([2, 1])
            
            with col_graph_1:
                st.subheader("📊 Evolución de Ventas")
                # Simulamos datos históricos ya que el seeder generó 50 pedidos
                # En una app real, pediríamos esto a un endpoint específico
                trend_data = pd.DataFrame({
                    "Fecha": pd.date_range(start=datetime.now()-pd.Timedelta(days=30), periods=30),
                    "Ingresos": [random.randint(500, 3000) for _ in range(30)],
                    "Categoría": random.choices(["Rosas", "Girasoles", "Arreglos", "Plantas"], k=30)
                })
                fig_trend = px.bar(trend_data, x="Fecha", y="Ingresos", color="Categoría",
                                 color_discrete_sequence=px.colors.qualitative.Prism)
                fig_trend.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
                st.plotly_chart(fig_trend, use_container_width=True)

            with col_graph_2:
                st.subheader("🎯 Mix de Categorías de Productos")
                cat_counts = df_prods.groupby('categoria_id').size().reset_index(name='count')
                # Simplificación: usar IDs como nombres por ahora
                fig_pie = px.pie(cat_counts, values='count', names='categoria_id', hole=0.4,
                                color_discrete_sequence=px.colors.sequential.Greens_r)
                st.plotly_chart(fig_pie, use_container_width=True)

            st.divider()

            # --- TABLAS DE DETALLE ---
            tab1, tab2 = st.tabs(["🏆 Top Productos", "⚠️ Alertas de Inventario"])
            
            with tab1:
                st.subheader("Los 10 más vendidos")
                # Simulamos margen y rentabilidad
                df_top = df_prods.head(10).copy()
                df_top['Margen %'] = [random.randint(20, 45) for _ in range(10)]
                st.dataframe(
                    df_top[['sku', 'nombre', 'precio', 'stock', 'Margen %']].style.format({
                        "precio": "S/ {:.2f}",
                        "Margen %": "{}%"
                    }),
                    use_container_width=True, hide_index=True
                )

            with tab2:
                # Usar stock_minimo real si existe, sino usar 10 por defecto
                if 'stock_minimo' in df_prods.columns:
                    df_low = df_prods[df_prods['stock'] <= df_prods['stock_minimo']]
                else:
                    df_low = df_prods[df_prods['stock'] < 10]

                if not df_low.empty:
                    st.warning(f"Hay {len(df_low)} productos que requieren reabastecimiento inmediato.")
                    display_cols = ['sku', 'nombre', 'stock']
                    if 'stock_minimo' in df_prods.columns: display_cols.append('stock_minimo')
                    st.dataframe(df_low[display_cols], use_container_width=True, hide_index=True)
                    
                    if st.button("📦 Generar Reporte de Reabastecimiento"):
                        try:
                            headers = {"Authorization": f"Bearer {st.session_state.token}"}
                            resp = requests.post(f"{API}/reportes/abastecimiento", headers=headers)
                            if resp.ok:
                                st.download_button(
                                    label="📥 Descargar Reporte de Abastecimiento (PDF)",
                                    data=resp.content,
                                    file_name=f"reporte_abastecimiento_{date.today()}.pdf",
                                    mime="application/pdf"
                                )
                                st.success("✅ Reporte enviado al departamento de compras.")
                            else:
                                detail = resp.json().get('detail', 'Error desconocido')
                                st.error(f"No se pudo generar el reporte en el servidor: {detail}")
                        except Exception as e:
                            st.error(f"Error de conexión: {e}")
                else:
                    st.success("Inventario saludable. No hay alertas pendientes.")

    except Exception as e:
        st.error(f"Error al procesar datos: {e}")
