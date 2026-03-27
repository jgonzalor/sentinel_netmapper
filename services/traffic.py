
from __future__ import annotations

import ipaddress

import pandas as pd


PRIVATE_NETS = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
]


def is_private_ip(value: str) -> bool:
    try:
        ip = ipaddress.ip_address(value)
        return any(ip in net for net in PRIVATE_NETS)
    except Exception:
        return False


def analyze_flows(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if df.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()

    data = df.copy()
    data.columns = [str(c).strip().lower().replace(" ", "_") for c in data.columns]

    if "bytes" not in data.columns:
        data["bytes"] = 0
    if "proto" not in data.columns:
        data["proto"] = "unknown"
    if "src" not in data.columns:
        data["src"] = ""
    if "dst" not in data.columns:
        data["dst"] = ""

    data["src_private"] = data["src"].astype(str).apply(is_private_ip)
    data["dst_private"] = data["dst"].astype(str).apply(is_private_ip)
    data["external_flow"] = (~data["src_private"]) | (~data["dst_private"])

    top_talkers = (
        data.groupby("src", dropna=False)["bytes"]
        .sum()
        .reset_index()
        .sort_values("bytes", ascending=False)
        .rename(columns={"src": "source"})
    )

    protocols = (
        data.groupby("proto", dropna=False)
        .agg(flows=("proto", "size"), total_bytes=("bytes", "sum"))
        .reset_index()
        .sort_values("flows", ascending=False)
    )

    if "status" not in data.columns:
        data["status"] = ""

    suspicious = data[
        (data["external_flow"]) | (data["status"].astype(str).str.lower().isin(["review", "alert", "suspicious"]))
    ].copy()

    return top_talkers, protocols, suspicious


def summarize_traffic(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"flows": 0, "bytes": 0, "external_flows": 0}

    data = df.copy()
    data.columns = [str(c).strip().lower().replace(" ", "_") for c in data.columns]
    if "bytes" not in data.columns:
        data["bytes"] = 0
    if "src" not in data.columns:
        data["src"] = ""
    if "dst" not in data.columns:
        data["dst"] = ""

    external = 0
    for _, row in data.iterrows():
        src_private = is_private_ip(str(row["src"]))
        dst_private = is_private_ip(str(row["dst"]))
        if (not src_private) or (not dst_private):
            external += 1

    return {
        "flows": int(len(data)),
        "bytes": int(pd.to_numeric(data["bytes"], errors="coerce").fillna(0).sum()),
        "external_flows": int(external),
    }
