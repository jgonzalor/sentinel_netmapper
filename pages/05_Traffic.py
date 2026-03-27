
from __future__ import annotations

import pandas as pd
import streamlit as st

from core.sample_data import traffic_df
from core.storage import store_run
from core.utils import read_table_file, to_excel_bytes, now_str
from services.traffic import analyze_flows, summarize_traffic

st.title("📡 Traffic")

st.write(
    "Analiza flujos de tráfico desde CSV/XLSX/JSON. Ideal para Zeek conn logs transformados a tabla, "
    "NetFlow exportado o datasets internos."
)

source_mode = st.radio("Fuente", ["sample", "upload"], horizontal=True)
df = traffic_df() if source_mode == "sample" else pd.DataFrame()

if source_mode == "upload":
    traffic_file = st.file_uploader("Tráfico (CSV/XLSX/JSON)", type=["csv", "xlsx", "xls", "json"])
    if traffic_file:
        df = read_table_file(traffic_file)

if not df.empty:
    summary = summarize_traffic(df)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.metric("Flows", summary["flows"])
    with c2:
        st.metric("Bytes", summary["bytes"])
    with c3:
        st.metric("Flows externos", summary["external_flows"])

    top_talkers, protocols, suspicious = analyze_flows(df)

    t1, t2, t3, t4 = st.tabs(["Raw", "Top talkers", "Protocols", "Suspicious"])
    with t1:
        st.dataframe(df, use_container_width=True)
    with t2:
        st.dataframe(top_talkers, use_container_width=True)
    with t3:
        st.dataframe(protocols, use_container_width=True)
    with t4:
        st.dataframe(suspicious, use_container_width=True)

    bundle = to_excel_bytes(
        {
            "raw": df,
            "top_talkers": top_talkers,
            "protocols": protocols,
            "suspicious": suspicious if not suspicious.empty else pd.DataFrame([{"info": "sin hallazgos"}]),
        }
    )
    st.download_button("Descargar análisis XLSX", bundle, f"traffic_{now_str().replace(':','').replace(' ','_').replace('-','')}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    if st.button("Guardar corrida de tráfico"):
        run_id = store_run("traffic", "traffic_run", summary, "traffic_summary", suspicious if not suspicious.empty else df)
        st.caption(f"Corrida guardada con ID: {run_id}")
else:
    st.info("Carga un archivo o usa el modo sample.")
