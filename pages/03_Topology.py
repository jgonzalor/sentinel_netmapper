
from __future__ import annotations

import streamlit as st

from core.sample_data import inventory_df, links_df
from core.utils import read_table_file, validate_required_columns
from services.topology import build_graph, graph_stats, graph_to_plotly, to_mermaid, to_dot

st.title("🗺️ Topology")

st.write("Carga inventario y enlaces, o usa los datos sample, para generar un diagrama automático.")

use_sample = st.toggle("Usar datos sample", value=True)

inventory = inventory_df()
links = links_df()

if not use_sample:
    inv_file = st.file_uploader("Inventario (CSV/XLSX/JSON)", type=["csv", "xlsx", "xls", "json"], key="topo_inv")
    links_file = st.file_uploader("Enlaces (CSV/XLSX/JSON)", type=["csv", "xlsx", "xls", "json"], key="topo_links")
    if inv_file:
        inventory = read_table_file(inv_file)
    if links_file:
        links = read_table_file(links_file)

ok_inv, missing_inv = validate_required_columns(inventory, ["hostname", "ip"])
ok_links, missing_links = validate_required_columns(links, ["source", "target"])

if not ok_inv:
    st.error(f"Inventario incompleto. Faltan columnas: {missing_inv}")
elif not ok_links:
    st.error(f"Enlaces incompletos. Faltan columnas: {missing_links}")
else:
    graph = build_graph(inventory, links)
    stats = graph_stats(graph)

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Nodos", stats["nodes"])
    with c2:
        st.metric("Enlaces", stats["edges"])
    with c3:
        st.metric("Componentes", stats["connected_components"])
    with c4:
        st.metric("Aislados", stats["isolated_nodes"])

    fig = graph_to_plotly(graph)
    st.plotly_chart(fig, use_container_width=True)

    t1, t2, t3 = st.tabs(["Inventario", "Enlaces", "Exportar diagrama"])
    with t1:
        st.dataframe(inventory, use_container_width=True)
    with t2:
        st.dataframe(links, use_container_width=True)
    with t3:
        mermaid_text = to_mermaid(links)
        dot_text = to_dot(links)
        st.code(mermaid_text, language="mermaid")
        st.download_button("Descargar Mermaid", mermaid_text.encode("utf-8"), "topology.mmd", "text/plain")
        st.download_button("Descargar DOT", dot_text.encode("utf-8"), "topology.dot", "text/plain")
