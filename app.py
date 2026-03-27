
from __future__ import annotations

import streamlit as st

from core.config import APP_NAME, APP_TAGLINE, ensure_directories
from core.storage import init_db, list_runs

ensure_directories()
init_db()

st.set_page_config(page_title=APP_NAME, page_icon="🌐", layout="wide")

st.title("🌐 Sentinel NetMapper MVP")
st.caption(APP_TAGLINE)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Módulos", 7)
with col2:
    st.metric("Estado", "Activo")
with col3:
    st.metric("DB", "SQLite")
with col4:
    st.metric("Exportación", "CSV / XLSX / JSON")

st.markdown(
    """
Bienvenido, colega.

Este proyecto está listo para subirlo a GitHub y ejecutarlo en Streamlit.
Desde el menú lateral podrás abrir:

- **Home**: resumen del sistema y últimas corridas
- **Discovery**: descubrimiento real o modo sample
- **Topology**: diagrama automático y exportación Mermaid/DOT
- **Verification**: validación de inventario, enlaces y configs
- **Traffic**: análisis de flujos y detección básica
- **Assets**: carga de inventario/enlaces y revisión histórica
- **Settings**: estado de integraciones y notas de despliegue
"""
)

st.subheader("Últimas corridas")
runs = list_runs(limit=10)
if runs.empty:
    st.info("Aún no hay corridas almacenadas. Ejecuta discovery, verification o traffic para empezar.")
else:
    st.dataframe(runs, use_container_width=True)

st.subheader("Recomendación operativa")
st.write(
    "Para pruebas reales de red interna, corre la app dentro de la red objetivo o por VPN. "
    "En Streamlit Cloud la parte más fuerte será el análisis de archivos, inventario, topología y verificación."
)
