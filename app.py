import streamlit as st
import pandas as pd
import os
import plotly.express as px

# --- 1. CONFIGURACIÓN DE PÁGINA Y TEMA PROFESIONAL ---
st.set_page_config(page_title="Finanzas Pro", layout="wide", page_icon="📊")

# Estilo CSS para fondo oscuro, tarjetas de métricas y bordes redondeados
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    [data-testid="stMetricValue"] { color: #00ffcc; }
    .stMetric { 
        background-color: #1f2937; 
        padding: 20px; 
        border-radius: 12px; 
        border: 1px solid #374151;
        box-shadow: 2px 2px 10px rgba(0,0,0,0.3);
    }
    div[data-testid="stExpander"] { 
        border: 1px solid #374151; 
        border-radius: 10px; 
        background-color: #161b22;
    }
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# --- 2. GESTIÓN DE DATOS (PERSISTENCIA) ---
ARCHIVO_DATOS = "mis_finanzas.csv"

def cargar_datos():
    if os.path.exists(ARCHIVO_DATOS):
        df = pd.read_csv(ARCHIVO_DATOS)
        df['Fecha'] = pd.to_datetime(df['Fecha'])
        return df
    return pd.DataFrame(columns=["Fecha", "Cuenta", "Categoría", "Monto"])

if 'movimientos' not in st.session_state:
    st.session_state.movimientos = cargar_datos()

def guardar_y_refrescar():
    st.session_state.movimientos.to_csv(ARCHIVO_DATOS, index=False)
    st.rerun()

# --- 3. LÓGICA DE NEGOCIO ---
def calcular_saldo(cuenta):
    df = st.session_state.movimientos
    return df[df['Cuenta'] == cuenta]['Monto'].sum()

# --- 4. BARRA LATERAL DE NAVEGACIÓN ---
with st.sidebar:
    st.title("📂 Menú")
    menu = st.radio("Seleccionar vista:", ["🏠 Registro Diario", "📈 Estadísticas y Balances"])
    st.divider()
    st.info("Tus datos se guardan automáticamente en 'mis_finanzas.csv'")

# --- PANTALLA A: REGISTRO DIARIO ---
if menu == "🏠 Registro Diario":
    st.title("💰 Mi Billetera Personal")
    
    # Métricas de Saldo Actual
    c1, c2, c3 = st.columns(3)
    c1.metric("🏦 Home Banking", f"${calcular_saldo('Home Banking'):,.2f}")
    c2.metric("💳 Mercado Pago", f"${calcular_saldo('Mercado Pago'):,.2f}")
    c3.metric("💵 Efectivo", f"${calcular_saldo('Efectivo'):,.2f}")

    st.divider()

    # Columnas de Ingreso / Egreso
    col_ing, col_egr = st.columns(2)
    
    with col_ing:
        with st.expander("➕ REGISTRAR INGRESO", expanded=True):
            monto_in = st.number_input("Monto a sumar", min_value=0.0, step=100.0, key="ing")
            cuenta_in = st.selectbox("Cuenta destino", ["Home Banking", "Mercado Pago", "Efectivo"], key="c_ing")
            cat_in = st.selectbox("Categoría", ["Sueldo", "Venta", "Transferencia", "Regalo", "Otros"], key="cat_ing")
            if st.button("Confirmar Ingreso", use_container_width=True):
                if monto_in > 0:
                    nuevo = pd.DataFrame([[pd.Timestamp.now(), cuenta_in, cat_in, monto_in]], columns=["Fecha", "Cuenta", "Categoría", "Monto"])
                    st.session_state.movimientos = pd.concat([st.session_state.movimientos, nuevo], ignore_index=True)
                    guardar_y_refrescar()

    with col_egr:
        with st.expander("➖ REGISTRAR EGRESO", expanded=True):
            monto_eg = st.number_input("Monto a descontar", min_value=0.0, step=100.0, key="eg")
            cuenta_eg = st.selectbox("Cuenta origen", ["Home Banking", "Mercado Pago", "Efectivo"], key="c_eg")
            cat_eg = st.selectbox("Categoría", ["Comida", "Servicios", "Ocio", "Transporte", "Salud", "Ropa"], key="cat_eg")
            if st.button("Confirmar Egreso", use_container_width=True, type="primary"):
                if monto_eg > 0:
                    nuevo = pd.DataFrame([[pd.Timestamp.now(), cuenta_eg, cat_eg, -monto_eg]], columns=["Fecha", "Cuenta", "Categoría", "Monto"])
                    st.session_state.movimientos = pd.concat([st.session_state.movimientos, nuevo], ignore_index=True)
                    guardar_y_refrescar()

    st.divider()

    # Historial con opción de borrar
    st.subheader("📋 Historial de Movimientos")
    df_his = st.session_state.movimientos.copy()
    
    if not df_his.empty:
        df_his['ID'] = df_his.index
        # Mostramos la tabla (ordenada por el más reciente arriba)
        st.dataframe(df_his[['ID', 'Fecha', 'Cuenta', 'Categoría', 'Monto']].sort_index(ascending=False), use_container_width=True)

        # Botón flotante para borrar
        with st.popover("🗑️ Eliminar un registro"):
            id_borrar = st.number_input("ID de la fila a borrar", min_value=0, max_value=int(df_his.index.max()), step=1)
            if st.button("Confirmar Borrado", type="primary"):
                st.session_state.movimientos = st.session_state.movimientos.drop(id_borrar).reset_index(drop=True)
                guardar_y_refrescar()
    else:
        st.info("No hay movimientos registrados todavía.")

# --- PANTALLA B: ESTADÍSTICAS ---
else:
    st.title("📊 Análisis y Balances")
    df = st.session_state.movimientos
    
    if df.empty:
        st.warning("Carga algunos datos primero para ver las estadísticas.")
    else:
        # Preparación de datos temporales
        df['Mes'] = df['Fecha'].dt.strftime('%Y-%m')
        df['Semana'] = df['Fecha'].dt.isocalendar().week
        
        tab1, tab2, tab3 = st.tabs(["📅 Por Mes", "📅 Por Semana", "🏷️ Por Categoría"])

        with tab1:
            res_mes = df.groupby('Mes')['Monto'].sum().reset_index()
            fig_mes = px.bar(res_mes, x='Mes', y='Monto', title="Balance Neto por Mes",
                             color='Monto', color_continuous_scale='RdYlGn', template="plotly_dark")
            st.plotly_chart(fig_mes, use_container_width=True)

        with tab2:
            res_sem = df.groupby('Semana')['Monto'].sum().reset_index()
            fig_sem = px.line(res_sem, x='Semana', y='Monto', title="Evolución Semanal del Saldo",
                              markers=True, template="plotly_dark")
            st.plotly_chart(fig_sem, use_container_width=True)

        with tab3:
            gastos = df[df['Monto'] < 0]
            if not gastos.empty:
                res_cat = gastos.groupby('Categoría')['Monto'].sum().abs().reset_index()
                fig_cat = px.pie(res_cat, values='Monto', names='Categoría', hole=0.5,
                                 title="¿En qué se va el dinero?", template="plotly_dark")
                st.plotly_chart(fig_cat, use_container_width=True)
            else:
                st.info("No hay egresos registrados para mostrar distribución.")