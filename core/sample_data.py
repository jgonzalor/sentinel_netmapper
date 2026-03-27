
from __future__ import annotations

import pandas as pd


def inventory_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "hostname": "core-sw-01",
                "ip": "10.0.0.1",
                "vendor": "Cisco",
                "model": "C9300",
                "role": "core",
                "status": "reachable",
                "management_port": 22,
                "reverse_dns": "core-sw-01.lab.local",
                "notes": "",
            },
            {
                "hostname": "dist-sw-01",
                "ip": "10.0.10.1",
                "vendor": "Cisco",
                "model": "C9200",
                "role": "distribution",
                "status": "reachable",
                "management_port": 22,
                "reverse_dns": "dist-sw-01.lab.local",
                "notes": "",
            },
            {
                "hostname": "fw-01",
                "ip": "10.0.254.1",
                "vendor": "Fortinet",
                "model": "FortiGate",
                "role": "firewall",
                "status": "reachable",
                "management_port": 443,
                "reverse_dns": "fw-01.lab.local",
                "notes": "",
            },
            {
                "hostname": "ap-01",
                "ip": "10.0.20.15",
                "vendor": "Ubiquiti",
                "model": "UAP",
                "role": "access",
                "status": "reachable",
                "management_port": 443,
                "reverse_dns": "ap-01.lab.local",
                "notes": "",
            },
            {
                "hostname": "cam-01",
                "ip": "10.0.30.21",
                "vendor": "Hikvision",
                "model": "DS-2CD",
                "role": "iot",
                "status": "unreachable",
                "management_port": 80,
                "reverse_dns": "",
                "notes": "equipo sin respuesta en última verificación",
            },
        ]
    )


def links_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"source": "core-sw-01", "target": "dist-sw-01", "link": "Ten1/1 ↔ Ten1/1", "state": "up", "notes": ""},
            {"source": "core-sw-01", "target": "fw-01", "link": "Ten1/2 ↔ port1", "state": "up", "notes": ""},
            {"source": "dist-sw-01", "target": "ap-01", "link": "Gi1/0/24 ↔ eth0", "state": "up", "notes": ""},
            {"source": "dist-sw-01", "target": "cam-01", "link": "Gi1/0/10 ↔ eth0", "state": "down", "notes": "revisar cableado"},
        ]
    )


def traffic_df() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"timestamp": "2026-03-27 08:00:01", "src": "10.0.10.15", "dst": "8.8.8.8", "proto": "DNS", "bytes": 120, "status": "ok"},
            {"timestamp": "2026-03-27 08:00:05", "src": "10.0.20.15", "dst": "10.0.254.1", "proto": "HTTPS", "bytes": 1840, "status": "ok"},
            {"timestamp": "2026-03-27 08:00:07", "src": "10.0.30.10", "dst": "185.199.108.153", "proto": "TLS", "bytes": 8050, "status": "review"},
            {"timestamp": "2026-03-27 08:00:11", "src": "10.0.30.10", "dst": "185.199.108.153", "proto": "TLS", "bytes": 9250, "status": "review"},
            {"timestamp": "2026-03-27 08:00:15", "src": "10.0.30.21", "dst": "203.0.113.10", "proto": "HTTP", "bytes": 550, "status": "review"},
        ]
    )
