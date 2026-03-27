
from __future__ import annotations

import streamlit as st

from core.sample_data import inventory_df, links_df, traffic_df
from core.storage import list_runs

st.title("🏠 Home")

inv = inventory_df()
links = links_df()
traf = traffic_df()

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Equipos", len(inv))
with c2:
    st.metric("Enlaces", len(links))
with c3:
    st.metric("Flujos sample", len(traf))
with c4:
    st.metric("No alcanzables", int((inv["status"] != "reachable").sum()))

st.markdown("### Vista rápida del inventario")
st.dataframe(inv, use_container_width=True)

st.markdown("### Últimas corridas")
runs = list_runs(limit=20)
if runs.empty:
    st.info("Todavía no hay corridas guardadas.")
else:
    st.dataframe(runs, use_container_width=True)
