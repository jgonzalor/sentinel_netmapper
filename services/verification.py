
from __future__ import annotations

import re
from collections import Counter
from typing import Iterable, List

import pandas as pd

from services.topology import build_graph


def verify_inventory(inventory: pd.DataFrame) -> pd.DataFrame:
    findings: List[dict] = []

    if inventory.empty:
        findings.append({"severity": "high", "category": "inventory", "check": "inventory_empty", "result": "failed", "detail": "No hay inventario para verificar."})
        return pd.DataFrame(findings)

    inv = inventory.copy().fillna("")

    dup_ips = inv["ip"].astype(str).value_counts()
    for ip, count in dup_ips.items():
        if ip and count > 1:
            findings.append({"severity": "high", "category": "inventory", "check": "duplicate_ip", "result": "failed", "detail": f"IP duplicada: {ip} aparece {count} veces."})

    missing_host = inv[inv["hostname"].astype(str).str.strip() == ""]
    if not missing_host.empty:
        findings.append({"severity": "medium", "category": "inventory", "check": "missing_hostname", "result": "warning", "detail": f"{len(missing_host)} equipo(s) sin hostname."})
    else:
        findings.append({"severity": "low", "category": "inventory", "check": "missing_hostname", "result": "passed", "detail": "Todos los equipos tienen hostname."})

    unreachable = inv[inv["status"].astype(str).str.lower() != "reachable"]
    if not unreachable.empty:
        findings.append({"severity": "medium", "category": "inventory", "check": "reachability", "result": "warning", "detail": f"{len(unreachable)} equipo(s) no alcanzables."})
    else:
        findings.append({"severity": "low", "category": "inventory", "check": "reachability", "result": "passed", "detail": "Todos los equipos aparecen alcanzables."})

    if "management_port" in inv.columns:
        missing_port = inv[(inv["status"].astype(str).str.lower() == "reachable") & (inv["management_port"].isna() | (inv["management_port"].astype(str) == ""))]
        if not missing_port.empty:
            findings.append({"severity": "medium", "category": "inventory", "check": "management_port", "result": "warning", "detail": f"{len(missing_port)} equipo(s) alcanzables sin puerto de gestión identificado."})
        else:
            findings.append({"severity": "low", "category": "inventory", "check": "management_port", "result": "passed", "detail": "Los equipos alcanzables tienen puerto de gestión detectado."})

    role_counts = Counter(inv["role"].astype(str).str.lower())
    if role_counts.get("unknown", 0) > 0:
        findings.append({"severity": "low", "category": "inventory", "check": "role_classification", "result": "warning", "detail": f"{role_counts.get('unknown', 0)} equipo(s) con rol desconocido."})
    else:
        findings.append({"severity": "low", "category": "inventory", "check": "role_classification", "result": "passed", "detail": "Todos los equipos tienen rol clasificado."})

    return pd.DataFrame(findings)


def verify_links(inventory: pd.DataFrame, links: pd.DataFrame) -> pd.DataFrame:
    findings: List[dict] = []

    if links.empty:
        findings.append({"severity": "medium", "category": "topology", "check": "links_empty", "result": "warning", "detail": "No hay enlaces para validar."})
        return pd.DataFrame(findings)

    names = set(inventory["hostname"].astype(str)) if not inventory.empty and "hostname" in inventory.columns else set()

    missing_nodes = []
    for _, row in links.fillna("").iterrows():
        for endpoint in [row.get("source", ""), row.get("target", "")]:
            if endpoint and names and endpoint not in names:
                missing_nodes.append(endpoint)
    if missing_nodes:
        findings.append({"severity": "high", "category": "topology", "check": "orphan_link_endpoints", "result": "failed", "detail": f"Enlaces con nodos ausentes en inventario: {sorted(set(missing_nodes))}"})
    else:
        findings.append({"severity": "low", "category": "topology", "check": "orphan_link_endpoints", "result": "passed", "detail": "Todos los enlaces apuntan a nodos existentes."})

    down_links = links[links["state"].astype(str).str.lower().isin(["down", "failed"])] if "state" in links.columns else pd.DataFrame()
    if not down_links.empty:
        findings.append({"severity": "medium", "category": "topology", "check": "link_state", "result": "warning", "detail": f"{len(down_links)} enlace(s) en estado down/failed."})
    else:
        findings.append({"severity": "low", "category": "topology", "check": "link_state", "result": "passed", "detail": "No se detectaron enlaces caídos."})

    graph = build_graph(inventory, links)
    isolated = list(graph.nodes()) if graph.number_of_nodes() == 1 else list(node for node in graph.nodes() if graph.degree(node) == 0)
    if isolated:
        findings.append({"severity": "medium", "category": "topology", "check": "isolated_nodes", "result": "warning", "detail": f"Nodos aislados: {isolated}"})
    else:
        findings.append({"severity": "low", "category": "topology", "check": "isolated_nodes", "result": "passed", "detail": "Sin nodos aislados."})

    return pd.DataFrame(findings)


DEFAULT_POLICY_RULES = [
    {"name": "snmp_public", "pattern": r"(?i)community\s+public", "severity": "high", "message": "Community pública detectada."},
    {"name": "telnet_enabled", "pattern": r"(?i)line\s+vty[\s\S]{0,120}transport input telnet", "severity": "high", "message": "Telnet habilitado en VTY."},
    {"name": "weak_ntp_absent", "pattern": r"(?i)ntp server", "severity": "medium", "message": "Sin NTP configurado.", "invert": True},
    {"name": "ssh_present", "pattern": r"(?i)ip ssh|ssh server enable", "severity": "low", "message": "SSH no detectado.", "invert": True},
]


def verify_config_text(config_text: str, rules: Iterable[dict] | None = None, source_name: str = "config.txt") -> pd.DataFrame:
    rules = list(rules or DEFAULT_POLICY_RULES)
    findings: List[dict] = []

    if not config_text.strip():
        return pd.DataFrame([{"severity": "high", "category": "config", "check": "config_empty", "result": "failed", "detail": f"Archivo vacío: {source_name}"}])

    for rule in rules:
        pattern = rule["pattern"]
        invert = bool(rule.get("invert", False))
        matched = re.search(pattern, config_text, flags=re.MULTILINE) is not None
        is_issue = (not matched) if invert else matched
        if is_issue:
            findings.append(
                {
                    "severity": rule.get("severity", "medium"),
                    "category": "config",
                    "check": rule["name"],
                    "result": "failed" if rule.get("severity", "medium") in {"high", "critical"} else "warning",
                    "detail": f"{source_name}: {rule.get('message', 'Incidencia detectada.')}",
                }
            )

    if not findings:
        findings.append({"severity": "low", "category": "config", "check": "policy_scan", "result": "passed", "detail": f"{source_name}: no se detectaron incidencias con las reglas por defecto."})

    return pd.DataFrame(findings)


def try_batfish_connection(coordinator_host: str = "localhost") -> dict:
    try:
        from pybatfish.client.commands import bf_init_snapshot  # noqa: F401
        return {"ok": True, "message": f"pybatfish importado correctamente. Coordinador esperado: {coordinator_host}"}
    except Exception as exc:
        return {"ok": False, "message": f"Batfish no disponible: {exc}"}
