
from __future__ import annotations

import importlib.util

import streamlit as st

from core.config import APP_NAME, APP_TAGLINE, COMMON_PROBE_PORTS

st.title("⚙️ Settings")

st.markdown(f"### {APP_NAME}")
st.caption(APP_TAGLINE)

def pkg_status(module_name: str) -> str:
    return "instalado" if importlib.util.find_spec(module_name) else "no instalado"

status_rows = [
    {"modulo": "streamlit", "estado": pkg_status("streamlit"), "uso": "frontend"},
    {"modulo": "pandas", "estado": pkg_status("pandas"), "uso": "tablas/análisis"},
    {"modulo": "plotly", "estado": pkg_status("plotly"), "uso": "gráficos"},
    {"modulo": "networkx", "estado": pkg_status("networkx"), "uso": "topología"},
    {"modulo": "napalm", "estado": pkg_status("napalm"), "uso": "discovery/validación opcional"},
    {"modulo": "pybatfish", "estado": pkg_status("pybatfish"), "uso": "verificación avanzada opcional"},
]

st.dataframe(status_rows, use_container_width=True)

st.markdown("### Puertos comunes de probe")
st.code(", ".join(str(p) for p in COMMON_PROBE_PORTS), language="text")

st.markdown("### Recomendaciones")
st.code(
    """
- Para discovery real, corre la app dentro de la red objetivo
- No expongas credenciales en la UI
- Para Streamlit Cloud, céntrate en análisis de archivos, topología y verificación
- Si quieres discovery SNMP/SSH serio, agrégalo como backend o worker interno
    """,
    language="text",
)
