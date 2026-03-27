
from __future__ import annotations

from typing import List

import pandas as pd

from core.config import COMMON_PROBE_PORTS
from core.sample_data import inventory_df, links_df
from core.utils import first_open_port, parse_targets, reverse_dns_lookup


def infer_role_by_port(port: int | None) -> str:
    if port == 22:
        return "network_device"
    if port == 443:
        return "appliance"
    if port == 3389:
        return "server"
    if port == 80:
        return "iot"
    if port == 161:
        return "snmp_device"
    return "unknown"


def vendor_hint_from_reverse_dns(name: str) -> str:
    name_low = (name or "").lower()
    if "cisco" in name_low:
        return "Cisco"
    if "forti" in name_low:
        return "Fortinet"
    if "ubnt" in name_low or "unifi" in name_low:
        return "Ubiquiti"
    return "Unknown"


def discover_sample() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    inventory = inventory_df()
    links = links_df()
    meta = {
        "mode": "sample",
        "total_devices": int(len(inventory)),
        "reachable_devices": int((inventory["status"] == "reachable").sum()),
    }
    return inventory, links, meta


def discover_tcp_probe(target_text: str, ports: list[int] | None = None, max_hosts: int = 128) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    ports = ports or COMMON_PROBE_PORTS
    targets = parse_targets(target_text, max_hosts=max_hosts)
    rows: List[dict] = []

    for ip in targets:
        mgmt = first_open_port(ip, ports)
        rev = reverse_dns_lookup(ip) if mgmt else ""
        status = "reachable" if mgmt else "unreachable"
        vendor = vendor_hint_from_reverse_dns(rev)
        role = infer_role_by_port(mgmt)
        rows.append(
            {
                "hostname": rev.split(".")[0] if rev else ip.replace(".", "-"),
                "ip": ip,
                "vendor": vendor,
                "model": "Unknown",
                "role": role,
                "status": status,
                "management_port": mgmt,
                "reverse_dns": rev,
                "notes": "",
            }
        )

    inventory = pd.DataFrame(rows)
    links = infer_links_by_subnet(inventory)
    meta = {
        "mode": "tcp_probe",
        "scanned_hosts": len(targets),
        "reachable_devices": int((inventory["status"] == "reachable").sum()) if not inventory.empty else 0,
        "ports": ports,
    }
    return inventory, links, meta


def infer_links_by_subnet(inventory: pd.DataFrame) -> pd.DataFrame:
    if inventory.empty or "ip" not in inventory.columns:
        return pd.DataFrame(columns=["source", "target", "link", "state", "notes"])

    inv = inventory.copy()
    inv["subnet_hint"] = inv["ip"].astype(str).apply(lambda x: ".".join(x.split(".")[:3]) if "." in x else x)
    reachable = inv[inv["status"].astype(str).str.lower() == "reachable"]

    edges: List[dict] = []
    for subnet, group in reachable.groupby("subnet_hint"):
        hosts = group.to_dict(orient="records")
        if len(hosts) < 2:
            continue
        anchor = hosts[0]
        for node in hosts[1:]:
            edges.append(
                {
                    "source": anchor["hostname"],
                    "target": node["hostname"],
                    "link": f"inferred-subnet {subnet}.0/24",
                    "state": "inferred",
                    "notes": "Enlace inferido por proximidad de subred",
                }
            )
    return pd.DataFrame(edges)


def try_napalm_get_facts(hostname: str, ip: str, username: str, password: str, driver: str = "ios") -> dict:
    try:
        from napalm import get_network_driver
    except Exception as exc:
        return {"ok": False, "error": f"NAPALM no disponible: {exc}"}

    try:
        driver_cls = get_network_driver(driver)
        device = driver_cls(hostname=ip, username=username, password=password)
        device.open()
        facts = device.get_facts()
        device.close()
        return {"ok": True, "facts": facts}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
