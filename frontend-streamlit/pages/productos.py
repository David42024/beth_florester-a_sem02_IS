import streamlit as st
import requests
import os
from dotenv import load_dotenv

load_dotenv()
API = os.getenv("BACKEND_URL", "http://localhost:8000")

# --- CONFIGURACIÓN ---
st.set_page_config(page_title="Bhet Florestería - Gestión de Productos", layout="wide")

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
st.title("📦 Gestión de Inventario")
st.write("Añade nuevos productos o actualiza el catálogo existente.")

# --- FORMULARIO DE CARGA ---
with st.container():
    st.markdown("""
        <style>
        .product-form {
            background: white;
            padding: 2rem;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        }
        </style>
    """, unsafe_allow_html=True)
    
    st.subheader("🆕 Añadir Nuevo Producto")
    
    with st.form("nuevo_producto", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            sku = st.text_input("SKU (Código único)", placeholder="Ej: ROS-001")
            nombre = st.text_input("Nombre del Producto", placeholder="Ej: Ramo de 24 Rosas")
            # Obtener categorías de la API
            try:
                cat_resp = requests.get(f"{API}/productos/categorias")
                if cat_resp.ok:
                    cats = cat_resp.json()
                    cat_options = {c['nombre']: c['id'] for c in cats}
                    categoria_nombre = st.selectbox("Categoría", options=list(cat_options.keys()))
                    categoria_id = cat_options[categoria_nombre]
                else:
                    st.error("Error al cargar categorías")
                    categoria_id = 1
            except:
                st.error("No se pudo conectar con la API para cargar categorías")
                categoria_id = 1

        with col2:
            precio_venta = st.number_input("Precio Venta (S/)", min_value=0.0, step=0.1)
            precio_compra = st.number_input("Precio Compra (S/)", min_value=0.0, step=0.1)
            stock = st.number_input("Stock Actual", min_value=0, step=1)
            stock_minimo = st.number_input("Stock Mínimo", min_value=0, step=1)
            imagen_url = st.text_input("URL de Imagen", placeholder="https://example.com/image.jpg")
        
        descripcion = st.text_area("Descripción (Opcional)")
        
        submitted = st.form_submit_button("🚀 Registrar Producto")
        
        if submitted:
            if not sku or not nombre:
                st.error("El SKU y el Nombre son obligatorios.")
            elif precio_venta <= precio_compra:
                st.error("El precio de venta debe ser mayor al precio de compra.")
            else:
                payload = {
                    "sku": sku,
                    "nombre": nombre,
                    "descripcion": descripcion,
                    "precio_venta": precio_venta,
                    "precio_compra": precio_compra,
                    "stock": stock,
                    "stock_minimo": stock_minimo,
                    "categoria_id": categoria_id,
                    "imagen_url": imagen_url
                }
                
                with st.spinner("Registrando en el sistema..."):
                    try:
                        resp = requests.post(f"{API}/productos", headers=headers, json=payload)
                        if resp.ok:
                            st.success(f"✅ Producto '{nombre}' registrado exitosamente.")
                            st.balloons()
                            st.rerun() # Refrescar para mostrar el nuevo producto
                        else:
                            detail = resp.json().get("detail", "Error desconocido")
                            st.error(f"❌ Error al registrar: {detail}")
                    except Exception as e:
                        st.error(f"❌ Error de conexión: {e}")

st.divider()

# --- ACTUALIZAR PRODUCTO ---
st.subheader("🔄 Actualizar Stock / Precios")
try:
    resp = requests.get(f"{API}/productos?limit=100", headers=headers)
    if resp.ok:
        prods = resp.json()["productos"]
        prod_options = {f"{p['sku']} - {p['nombre']}": p for p in prods}
        
        selected_prod_name = st.selectbox("Seleccionar Producto para editar", options=[""] + list(prod_options.keys()))
        
        if selected_prod_name:
            p = prod_options[selected_prod_name]
            with st.form("update_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_p_venta = st.number_input("Nuevo Precio Venta (S/)", value=float(p['precio_venta']), min_value=0.0)
                    new_p_compra = st.number_input("Nuevo Precio Compra (S/)", value=float(p['precio_compra']), min_value=0.0)
                with col2:
                    new_stock = st.number_input("Nuevo Stock Actual", value=int(p['stock']), min_value=0)
                    new_stock_min = st.number_input("Nuevo Stock Mínimo", value=int(p['stock_minimo']), min_value=0)
                
                if st.form_submit_button("💾 Guardar Cambios"):
                    if new_p_venta <= new_p_compra:
                        st.error("El precio de venta debe ser mayor al precio de compra.")
                    else:
                        upd_payload = {
                            "precio_venta": new_p_venta,
                            "precio_compra": new_p_compra,
                            "stock": new_stock,
                            "stock_minimo": new_stock_min
                        }
                        upd_resp = requests.put(f"{API}/productos/{p['id']}", headers=headers, json=upd_payload)
                        if upd_resp.ok:
                            st.success("Producto actualizado correctamente.")
                            st.rerun()
                        else:
                            st.error(f"Error al actualizar: {upd_resp.json().get('detail')}")
except Exception as e:
    st.error(f"Error en la sección de actualización: {e}")

st.divider()
st.subheader("📋 Catálogo Actual")
try:
    resp = requests.get(f"{API}/productos?limit=50", headers=headers)
    if resp.ok:
        data = resp.json()
        productos = data["productos"]
        import pandas as pd
        df = pd.DataFrame(productos)
        if not df.empty:
            st.dataframe(
                df[['sku', 'nombre', 'precio_venta', 'precio_compra', 'stock', 'stock_minimo']], 
                use_container_width=True, 
                hide_index=True
            )
        else:
            st.info("No hay productos registrados aún.")
except:
    st.error("Error al cargar el catálogo de productos.")
