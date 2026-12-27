"""NetworkX graph intelligence capabilities for Reasoning & Optimization."""

from __future__ import annotations

from typing import Any

import networkx as nx

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "reasoning.graph.networkx_pagerank",
    "name": "NetworkX PageRank Centrality Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Compute PageRank centrality scores over a directed weighted graph using NetworkX.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Brin & Page 1998", "NetworkX pagerank"],
    "dependencies": ["networkx"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {
            "edges": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["u", "v"],
                    "properties": {"u": {"type": "string"}, "v": {"type": "string"}, "w": {"type": "number"}},
                },
            },
            "alpha": {"type": "number", "minimum": 0.1, "maximum": 0.99},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["scores", "top_node"],
        "properties": {"scores": {"type": "object"}, "top_node": {"type": "string"}},
    },
})
def networkx_pagerank(edges: list[dict[str, Any]], alpha: float = 0.85) -> dict[str, Any]:
    g = nx.DiGraph()
    for e in edges:
        g.add_edge(e["u"], e["v"], weight=float(e.get("w", 1.0)))
    pr = nx.pagerank(g, alpha=alpha)
    rounded = {k: round(float(v), 6) for k, v in sorted(pr.items(), key=lambda kv: -kv[1])}
    top = next(iter(rounded))
    return {"scores": rounded, "top_node": top}


@capability_tool({
    "tool_id": "reasoning.graph.networkx_articulation_bridges",
    "name": "NetworkX Articulation Points & Bridges Analyzer",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Identify critical single-point-of-failure vertices (articulation points) and edges (bridges) in an undirected graph.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["NetworkX biconnected components"],
    "dependencies": ["networkx"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {
            "edges": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["articulation_points", "bridges"],
        "properties": {"articulation_points": {"type": "array"}, "bridges": {"type": "array"}},
    },
})
def networkx_articulation_bridges(edges: list[list[str]]) -> dict[str, Any]:
    g = nx.Graph()
    g.add_edges_from((a, b) for a, b in edges)
    aps = sorted(str(x) for x in nx.articulation_points(g))
    brs = sorted([sorted([str(u), str(v)]) for u, v in nx.bridges(g)])
    return {"articulation_points": aps, "bridges": brs}


@capability_tool({
    "tool_id": "reasoning.graph.networkx_bipartite_match",
    "name": "NetworkX Maximum Bipartite Matching Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Compute maximum cardinality matching between left and right node sets in a bipartite graph via Hopcroft-Karp.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Hopcroft & Karp 1973", "NetworkX bipartite"],
    "dependencies": ["networkx"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["left_nodes", "edges"],
        "properties": {
            "left_nodes": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "edges": {"type": "array", "items": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matching", "match_count"],
        "properties": {"matching": {"type": "object"}, "match_count": {"type": "integer"}},
    },
})
def networkx_bipartite_match(left_nodes: list[str], edges: list[list[str]]) -> dict[str, Any]:
    g = nx.Graph()
    g.add_nodes_from(left_nodes, bipartite=0)
    right_nodes = [v for _, v in edges]
    g.add_nodes_from(right_nodes, bipartite=1)
    g.add_edges_from((u, v) for u, v in edges)
    raw = nx.bipartite.maximum_matching(g, top_nodes=set(left_nodes))
    left_set = set(left_nodes)
    pairs = {u: v for u, v in raw.items() if u in left_set}
    return {"matching": pairs, "match_count": len(pairs)}


@capability_tool({
    "tool_id": "reasoning.graph.networkx_community_modularity",
    "name": "NetworkX Greedy Modularity Community Detector",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "search_graphs",
    "description": "Partition an undirected graph into dense communities via Clauset-Newman-Moore greedy modularity optimization.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Clauset, Newman, Moore 2004", "NetworkX community"],
    "dependencies": ["networkx"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges"],
        "properties": {
            "edges": {
                "type": "array",
                "minItems": 1,
                "items": {"type": "array", "items": {"type": "string"}, "minItems": 2, "maxItems": 2},
            }
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["communities", "community_count"],
        "properties": {"communities": {"type": "array"}, "community_count": {"type": "integer"}},
    },
})
def networkx_community_modularity(edges: list[list[str]]) -> dict[str, Any]:
    g = nx.Graph()
    g.add_edges_from((a, b) for a, b in edges)
    comms = [sorted(str(n) for n in c) for c in nx.community.greedy_modularity_communities(g)]
    return {"communities": comms, "community_count": len(comms)}


@capability_tool({
    "tool_id": "reasoning.graph.networkx_max_flow",
    "name": "NetworkX Maximum Network Flow Solver",
    "version": "1.0.0",
    "category": "reasoning",
    "subcategory": "constraints_lp",
    "description": "Compute exact maximum flow value and per-edge flow allocations from source to sink in a capacitated directed network.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Ford-Fulkerson / Edmonds-Karp", "NetworkX maximum_flow"],
    "dependencies": ["networkx"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["edges", "source", "sink"],
        "properties": {
            "edges": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["u", "v", "capacity"],
                    "properties": {"u": {"type": "string"}, "v": {"type": "string"}, "capacity": {"type": "number", "minimum": 0}},
                },
            },
            "source": {"type": "string"},
            "sink": {"type": "string"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["max_flow", "flow_dict"],
        "properties": {"max_flow": {"type": "number"}, "flow_dict": {"type": "object"}},
    },
})
def networkx_max_flow(edges: list[dict[str, Any]], source: str, sink: str) -> dict[str, Any]:
    g = nx.DiGraph()
    for e in edges:
        g.add_edge(e["u"], e["v"], capacity=float(e["capacity"]))
    val, flow_dict = nx.maximum_flow(g, source, sink)
    return {"max_flow": round(float(val), 6), "flow_dict": flow_dict}
