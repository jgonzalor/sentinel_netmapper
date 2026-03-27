
from __future__ import annotations

import streamlit as st

from core.sample_data import inventory_df, links_df
from core.storage import list_runs, get_run_payload

st.title("🧱 Assets")

st.write("Revisa inventario, enlaces y corridas históricas almacenadas en SQLite.")

tab1, tab2, tab3 = st.tabs(["Inventario sample", "Enlaces sample", "Histórico"])

with tab1:
    st.dataframe(inventory_df(), use_container_width=True)

with tab2:
    st.dataframe(links_df(), use_container_width=True)

with tab3:
    runs = list_runs(limit=100)
    if runs.empty:
        st.info("Sin corridas almacenadas.")
    else:
        st.dataframe(runs, use_container_width=True)
        run_id = st.number_input("Ver payload de corrida ID", min_value=1, value=1, step=1)
        if st.button("Cargar payload"):
            payload = get_run_payload(int(run_id))
            if payload.empty:
                st.warning("No se encontró payload para ese ID.")
            else:
                st.dataframe(payload, use_container_width=True)
