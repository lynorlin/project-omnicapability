"""Phase 11 expanded verified capabilities for Gaming Utilities."""

from __future__ import annotations

import zlib
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "gaming.performance_telemetry.dlss_frame_gen_pacing_est",
    "name": "Interpolated Frame-Generation Perceived FPS vs Base Latency Model",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute interpolated display FPS vs base render FPS and latency floor warning threshold (<40 base FPS).",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Optical Flow Frame Interpolation Base-Rate Tradeoff"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["base_fps", "multiplier"],
        "properties": {"base_fps": {"type": "number", "exclusiveMinimum": 0}, "multiplier": {"type": "integer", "enum": [2, 3, 4]}},
    },
    "output_schema": {
        "type": "object",
        "required": ["presented_fps", "base_frame_ms", "responsive_base_ok"],
        "properties": {"presented_fps": {"type": "number"}, "base_frame_ms": {"type": "number"}, "responsive_base_ok": {"type": "boolean"}},
    },
})
def dlss_frame_gen_pacing_est(base_fps: float, multiplier: int = 2) -> dict[str, Any]:
    """Compare optical-flow frame generation output FPS vs underlying input cadence."""
    return {
        "presented_fps": round(base_fps * multiplier, 2),
        "base_frame_ms": round(1000.0 / base_fps, 3),
        "responsive_base_ok": base_fps >= 40.0,
    }


@capability_tool({
    "tool_id": "gaming.network_diagnostics.packet_loss_burst_len_stats",
    "name": "Gilbert-Elliott Packet Delivery Burst Outage Analyzer",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Compute aggregate packet loss %, maximum consecutive dropped packet burst, and burst event count.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Gilbert-Elliott Burst Packet Loss Telemetry"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["received_flags"],
        "properties": {"received_flags": {"type": "array", "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["loss_pct", "max_burst_loss", "burst_episodes"],
        "properties": {"loss_pct": {"type": "number"}, "max_burst_loss": {"type": "integer"}, "burst_episodes": {"type": "integer"}},
    },
})
def packet_loss_burst_len_stats(received_flags: list[bool]) -> dict[str, Any]:
    """Summarize packet loss rate and consecutive drop bursts."""
    if len(received_flags) < 2:
        raise ValueError("received_flags must contain >= 2 observations.")
    lost = 0
    max_burst = 0
    cur = 0
    episodes = 0
    for ok in received_flags:
        if not ok:
            lost += 1
            if cur == 0:
                episodes += 1
            cur += 1
            max_burst = max(max_burst, cur)
        else:
            cur = 0
    return {
        "loss_pct": round((lost / len(received_flags)) * 100.0, 3),
        "max_burst_loss": max_burst,
        "burst_episodes": episodes,
    }


@capability_tool({
    "tool_id": "gaming.library_saves.save_file_compression_ratio",
    "name": "In-Memory Game Save Snapshot Zlib Compression Savings Estimator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "library_saves",
    "description": "Measure raw vs zlib level-6 compressed byte footprint and space savings percentage for save payloads.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 1950 Zlib Deflate Save State Archival"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["save_payload"],
        "properties": {"save_payload": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["raw_bytes", "compressed_bytes", "savings_pct"],
        "properties": {"raw_bytes": {"type": "integer"}, "compressed_bytes": {"type": "integer"}, "savings_pct": {"type": "number"}},
    },
})
def save_file_compression_ratio(save_payload: str) -> dict[str, Any]:
    """Measure zlib compression ratio of serialized save payload strings."""
    if not save_payload:
        raise ValueError("save_payload must not be empty.")
    raw = save_payload.encode("utf-8")
    comp = zlib.compress(raw, level=6)
    savings = (1.0 - (len(comp) / len(raw))) * 100.0
    return {"raw_bytes": len(raw), "compressed_bytes": len(comp), "savings_pct": round(savings, 2)}


@capability_tool({
    "tool_id": "gaming.performance_telemetry.ram_dual_channel_bandwidth_calc",
    "name": "System DRAM Single/Dual/Quad Channel Peak GB/s Calculator",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "performance_telemetry",
    "description": "Compute theoretical memory bandwidth (GB/s) from DDR MT/s speed, channel count, and per-channel bus width.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["JEDEC DDR4/DDR5 Memory Channel Bandwidth Formula"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["mt_per_sec", "channels"],
        "properties": {
            "mt_per_sec": {"type": "number", "minimum": 800},
            "channels": {"type": "integer", "minimum": 1, "maximum": 12},
            "bus_bits_per_channel": {"type": "integer", "enum": [64, 32]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["theoretical_gb_per_sec"],
        "properties": {"theoretical_gb_per_sec": {"type": "number"}},
    },
})
def ram_dual_channel_bandwidth_calc(
    mt_per_sec: float,
    channels: int,
    bus_bits_per_channel: int = 64,
) -> dict[str, Any]:
    """Calculate peak theoretical memory throughput in GB/s."""
    bw = (mt_per_sec * 1e6 * channels * (bus_bits_per_channel / 8.0)) / 1e9
    return {"theoretical_gb_per_sec": round(bw, 2), "is_multichannel": channels >= 2}


@capability_tool({
    "tool_id": "gaming.network_diagnostics.nat_type_p2p_reachability_matrix",
    "name": "NAT Topology Peer-to-Peer Session Reachability Classifier",
    "version": "1.0.0",
    "category": "gaming",
    "subcategory": "network_diagnostics",
    "description": "Determine whether two players behind Open, Moderate, or Strict NAT can connect directly or require TURN relay.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RFC 4787 NAT Behavioral Requirements for UDP Hole Punching"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["nat_host", "nat_peer"],
        "properties": {
            "nat_host": {"type": "string", "enum": ["open", "moderate", "strict"]},
            "nat_peer": {"type": "string", "enum": ["open", "moderate", "strict"]},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["direct_p2p_possible", "requires_relay"],
        "properties": {"direct_p2p_possible": {"type": "boolean"}, "requires_relay": {"type": "boolean"}},
    },
})
def nat_type_p2p_reachability_matrix(nat_host: str, nat_peer: str) -> dict[str, Any]:
    """Evaluate NAT hole-punching feasibility between two endpoints."""
    pair = {nat_host, nat_peer}
    if "open" in pair:
        direct = True
    elif nat_host == "moderate" and nat_peer == "moderate":
        direct = True
    else:
        direct = False
    return {"direct_p2p_possible": direct, "requires_relay": not direct}
