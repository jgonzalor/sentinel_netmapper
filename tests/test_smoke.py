
from core.sample_data import inventory_df, links_df, traffic_df
from services.topology import build_graph
from services.verification import verify_inventory, verify_links
from services.traffic import analyze_flows


def test_graph_builds():
    g = build_graph(inventory_df(), links_df())
    assert g.number_of_nodes() >= 1
    assert g.number_of_edges() >= 1


def test_inventory_verification_returns_df():
    df = verify_inventory(inventory_df())
    assert not df.empty
    assert "severity" in df.columns


def test_links_verification_returns_df():
    df = verify_links(inventory_df(), links_df())
    assert not df.empty
    assert "category" in df.columns


def test_traffic_analysis_runs():
    top, proto, suspicious = analyze_flows(traffic_df())
    assert not top.empty
    assert not proto.empty
