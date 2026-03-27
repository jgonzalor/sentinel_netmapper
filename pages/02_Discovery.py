
from __future__ import annotations

import streamlit as st

from core.config import COMMON_PROBE_PORTS
from core.storage import store_run
from core.utils import now_str, to_excel_bytes, df_to_json_bytes
from services.discovery import discover_sample, discover_tcp_probe

st.title("🔎 Discovery")

st.write(
    "Este módulo puede trabajar en modo **sample** o en modo **TCP probe** sobre puertos comunes. "
    "Para una red real, ejecútalo desde un equipo con visibilidad hacia la red objetivo."
)

mode = st.radio("Modo", ["sample", "tcp_probe"], horizontal=True)

with st.form("discovery_form"):
    targets = st.text_area(
        "IPs o rangos (uno por línea)",
        value="10.0.0.1\n10.0.10.1\n10.0.254.1" if mode == "sample" else "",
        height=120,
        help="Acepta IP individual o CIDR, por ejemplo 192.168.1.0/24",
    )
    probe_ports = st.multiselect("Puertos a probar", COMMON_PROBE_PORTS, default=COMMON_PROBE_PORTS)
    max_hosts = st.slider("Máximo de hosts por corrida", min_value=8, max_value=512, value=64, step=8)
    submitted = st.form_submit_button("Ejecutar discovery")

if submitted:
    if mode == "sample":
        inventory, links, meta = discover_sample()
    else:
        inventory, links, meta = discover_tcp_probe(targets, ports=probe_ports, max_hosts=max_hosts)

    st.success(f"Corrida ejecutada: {now_str()}")
    st.json(meta)

    tab1, tab2, tab3 = st.tabs(["Inventario", "Enlaces", "Exportación"])
    with tab1:
        st.dataframe(inventory, use_container_width=True)
    with tab2:
        st.dataframe(links, use_container_width=True)
    with tab3:
        name_prefix = f"discovery_{mode}_{now_str().replace(':', '').replace(' ', '_').replace('-', '')}"
        st.download_button("Descargar inventario CSV", inventory.to_csv(index=False).encode("utf-8"), f"{name_prefix}_inventory.csv", "text/csv")
        st.download_button("Descargar enlaces CSV", links.to_csv(index=False).encode("utf-8"), f"{name_prefix}_links.csv", "text/csv")
        bundle = to_excel_bytes({"inventory": inventory, "links": links})
        st.download_button("Descargar bundle XLSX", bundle, f"{name_prefix}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        st.download_button("Descargar inventario JSON", df_to_json_bytes(inventory), f"{name_prefix}_inventory.json", "application/json")

    run_id = store_run("discovery", f"discovery_{mode}", meta, "inventory", inventory)
    st.caption(f"Corrida guardada en SQLite con ID: {run_id}")
