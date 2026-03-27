
from __future__ import annotations

import io
import json
import ipaddress
import socket
from datetime import datetime
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

import pandas as pd


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def safe_filename(prefix: str, suffix: str) -> str:
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{ts}.{suffix.lstrip('.')}"


def parse_targets(text: str, max_hosts: int = 256) -> List[str]:
    hosts: List[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        try:
            if "/" in line:
                net = ipaddress.ip_network(line, strict=False)
                for host in net.hosts():
                    hosts.append(str(host))
                    if len(hosts) >= max_hosts:
                        return list(dict.fromkeys(hosts))[:max_hosts]
            else:
                ipaddress.ip_address(line)
                hosts.append(line)
                if len(hosts) >= max_hosts:
                    return list(dict.fromkeys(hosts))[:max_hosts]
        except ValueError:
            continue
    return list(dict.fromkeys(hosts))[:max_hosts]


def reverse_dns_lookup(ip: str) -> str:
    try:
        host, _, _ = socket.gethostbyaddr(ip)
        return host
    except Exception:
        return ""


def port_open(ip: str, port: int, timeout: float = 0.35) -> bool:
    try:
        with socket.create_connection((ip, port), timeout=timeout):
            return True
    except Exception:
        return False


def first_open_port(ip: str, ports: Sequence[int], timeout: float = 0.35) -> int | None:
    for port in ports:
        if port_open(ip, port, timeout=timeout):
            return port
    return None


def normalize_dataframe_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    return df


def read_table_file(uploaded_file) -> pd.DataFrame:
    name = uploaded_file.name.lower()
    if name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    elif name.endswith(".xlsx") or name.endswith(".xls"):
        df = pd.read_excel(uploaded_file)
    elif name.endswith(".json"):
        raw = json.load(uploaded_file)
        df = pd.DataFrame(raw)
    else:
        raise ValueError("Formato no soportado. Usa CSV, XLSX o JSON.")
    return normalize_dataframe_columns(df)


def to_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for sheet_name, df in sheets.items():
            df.to_excel(writer, index=False, sheet_name=sheet_name[:31])
    buffer.seek(0)
    return buffer.read()


def validate_required_columns(df: pd.DataFrame, required: Iterable[str]) -> Tuple[bool, List[str]]:
    missing = [col for col in required if col not in df.columns]
    return len(missing) == 0, missing


def df_to_json_bytes(df: pd.DataFrame) -> bytes:
    return df.to_json(orient="records", force_ascii=False, indent=2).encode("utf-8")


def save_bytes(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
