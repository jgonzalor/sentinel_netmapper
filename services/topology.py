
from __future__ import annotations

import networkx as nx
import pandas as pd
import plotly.graph_objects as go


def build_graph(inventory: pd.DataFrame, links: pd.DataFrame) -> nx.Graph:
    g = nx.Graph()

    if not inventory.empty:
        for _, row in inventory.fillna("").iterrows():
            g.add_node(
                row.get("hostname", "unknown"),
                ip=row.get("ip", ""),
                role=row.get("role", "unknown"),
                status=row.get("status", "unknown"),
                vendor=row.get("vendor", ""),
            )

    if not links.empty:
        for _, row in links.fillna("").iterrows():
            src = row.get("source")
            dst = row.get("target")
            if src and dst:
                g.add_edge(src, dst, link=row.get("link", ""), state=row.get("state", ""), notes=row.get("notes", ""))

    return g


def graph_stats(g: nx.Graph) -> dict:
    return {
        "nodes": g.number_of_nodes(),
        "edges": g.number_of_edges(),
        "connected_components": nx.number_connected_components(g) if g.number_of_nodes() else 0,
        "isolated_nodes": len(list(nx.isolates(g))) if g.number_of_nodes() else 0,
    }


def graph_to_plotly(g: nx.Graph) -> go.Figure:
    if g.number_of_nodes() == 0:
        return go.Figure()

    if g.number_of_nodes() == 1:
        pos = {list(g.nodes())[0]: (0.0, 0.0)}
    else:
        pos = nx.spring_layout(g, seed=42, k=1.25)

    edge_x = []
    edge_y = []
    for source, target in g.edges():
        x0, y0 = pos[source]
        x1, y1 = pos[target]
        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        hoverinfo="none",
        line={"width": 1},
    )

    node_x = []
    node_y = []
    text = []
    hover = []
    symbols = []
    for node, attrs in g.nodes(data=True):
        x, y = pos[node]
        node_x.append(x)
        node_y.append(y)
        text.append(node)
        hover.append(
            "<br>".join(
                [
                    f"<b>{node}</b>",
                    f"IP: {attrs.get('ip', '')}",
                    f"Rol: {attrs.get('role', '')}",
                    f"Estado: {attrs.get('status', '')}",
                    f"Vendor: {attrs.get('vendor', '')}",
                ]
            )
        )
        role = str(attrs.get("role", "")).lower()
        if "firewall" in role:
            symbols.append("square")
        elif "core" in role:
            symbols.append("diamond")
        elif "server" in role:
            symbols.append("hexagon")
        else:
            symbols.append("circle")

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=text,
        textposition="top center",
        hovertext=hover,
        hoverinfo="text",
        marker={"size": 22, "symbol": symbols, "line": {"width": 1}},
    )

    fig = go.Figure(data=[edge_trace, node_trace])
    fig.update_layout(
        showlegend=False,
        margin=dict(l=20, r=20, t=20, b=20),
        xaxis=dict(showgrid=False, zeroline=False, visible=False),
        yaxis=dict(showgrid=False, zeroline=False, visible=False),
        height=620,
    )
    return fig


def to_mermaid(links: pd.DataFrame) -> str:
    lines = ["graph TD"]
    if links.empty:
        lines.append("    EMPTY[Sin enlaces]")
        return "\n".join(lines)

    for _, row in links.fillna("").iterrows():
        src = sanitize_id(str(row.get("source", "source")))
        dst = sanitize_id(str(row.get("target", "target")))
        src_label = str(row.get("source", src))
        dst_label = str(row.get("target", dst))
        lines.append(f"    {src}[{src_label}] --> {dst}[{dst_label}]")
    return "\n".join(lines)


def to_dot(links: pd.DataFrame) -> str:
    lines = ["graph topology {"]
    if links.empty:
        lines.append('    "Sin datos";')
    else:
        for _, row in links.fillna("").iterrows():
            src = str(row.get("source", "source"))
            dst = str(row.get("target", "target"))
            lines.append(f'    "{src}" -- "{dst}";')
    lines.append("}")
    return "\n".join(lines)


def sanitize_id(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value)
