
from __future__ import annotations

import pandas as pd
import streamlit as st

from core.sample_data import inventory_df, links_df
from core.storage import store_run
from core.utils import read_table_file, to_excel_bytes, now_str
from services.verification import verify_inventory, verify_links, verify_config_text, try_batfish_connection

st.title("✅ Verification")

st.write("Valida inventario, enlaces y archivos de configuración. También deja lista la integración futura con Batfish.")

source_mode = st.radio("Fuente de datos", ["sample", "upload"], horizontal=True)

if source_mode == "sample":
    inventory = inventory_df()
    links = links_df()
else:
    inv_file = st.file_uploader("Inventario (CSV/XLSX/JSON)", type=["csv", "xlsx", "xls", "json"], key="ver_inv")
    links_file = st.file_uploader("Enlaces (CSV/XLSX/JSON)", type=["csv", "xlsx", "xls", "json"], key="ver_links")
    inventory = read_table_file(inv_file) if inv_file else pd.DataFrame()
    links = read_table_file(links_file) if links_file else pd.DataFrame()

config_file = st.file_uploader("Archivo de configuración opcional (txt/cfg/conf/log)", type=["txt", "cfg", "conf", "log"])

if st.button("Ejecutar verificación", type="primary"):
    inv_findings = verify_inventory(inventory)
    link_findings = verify_links(inventory, links)
    cfg_findings = pd.DataFrame()

    if config_file is not None:
        config_text = config_file.read().decode("utf-8", errors="ignore")
        cfg_findings = verify_config_text(config_text, source_name=config_file.name)

    findings = pd.concat([inv_findings, link_findings, cfg_findings], ignore_index=True)
    if not findings.empty:
        findings = findings.sort_values(["severity", "category", "check"], ascending=[True, True, True])

    st.success("Verificación completada.")
    st.dataframe(findings, use_container_width=True)

    severity_counts = findings["severity"].value_counts().to_dict() if not findings.empty else {}
    st.json({"summary": severity_counts})

    bundle = to_excel_bytes(
        {
            "inventory_findings": inv_findings,
            "link_findings": link_findings,
            "config_findings": cfg_findings if not cfg_findings.empty else pd.DataFrame([{"info": "sin config"}]),
            "all_findings": findings if not findings.empty else pd.DataFrame([{"info": "sin hallazgos"}]),
        }
    )
    st.download_button("Descargar findings XLSX", bundle, f"verification_{now_str().replace(':','').replace(' ','_').replace('-','')}.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    run_id = store_run("verification", "verification_run", {"source_mode": source_mode, "total_findings": len(findings)}, "findings", findings if not findings.empty else pd.DataFrame([{"info": "sin hallazgos"}]))
    st.caption(f"Corrida guardada con ID: {run_id}")

st.divider()
st.subheader("Estado de integración Batfish")
status = try_batfish_connection()
if status["ok"]:
    st.success(status["message"])
else:
    st.info(status["message"])
