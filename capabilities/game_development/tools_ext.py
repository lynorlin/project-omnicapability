"""Game Development Phase 2 capabilities (caves, 8-dir navgrid, XP curves, dialogue validation, Roblox DataStore)."""

from __future__ import annotations

import heapq
import math
import random
from collections import deque
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "game.world.cellular_cave",
    "name": "Cellular Automata Procedural Cave Generator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Generate organic 2D caverns using 4-5 cellular automata smoothing and report open tile ratio and connected region count.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Johnson et al. Cellular Automata Cave Generation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "properties": {
            "width": {"type": "integer", "minimum": 12, "maximum": 100},
            "height": {"type": "integer", "minimum": 12, "maximum": 100},
            "fill_prob": {"type": "number", "minimum": 0.2, "maximum": 0.7},
            "iterations": {"type": "integer", "minimum": 1, "maximum": 8},
            "seed": {"type": "integer"},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["ascii_map", "open_ratio", "regions"],
        "properties": {"ascii_map": {"type": "string"}, "open_ratio": {"type": "number"}, "regions": {"type": "integer"}},
    },
})
def cellular_cave(
    width: int = 32, height: int = 20, fill_prob: float = 0.45, iterations: int = 4, seed: int = 9
) -> dict[str, Any]:
    rng = random.Random(seed)
    grid = [
        [1 if (x == 0 or y == 0 or x == width - 1 or y == height - 1 or rng.random() < fill_prob) else 0 for x in range(width)]
        for y in range(height)
    ]
    for _ in range(iterations):
        nxt = [[1] * width for _ in range(height)]
        for y in range(1, height - 1):
            for x in range(1, width - 1):
                walls = sum(grid[y + dy][x + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if not (dx == 0 and dy == 0))
                nxt[y][x] = 1 if (walls >= 5 or (grid[y][x] == 1 and walls >= 4)) else 0
        grid = nxt

    visited = [[False] * width for _ in range(height)]
    regions = 0
    open_tiles = 0
    for y in range(height):
        for x in range(width):
            if grid[y][x] == 0:
                open_tiles += 1
                if not visited[y][x]:
                    regions += 1
                    q = deque([(y, x)])
                    visited[y][x] = True
                    while q:
                        cy, cx = q.popleft()
                        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < height and 0 <= nx < width and grid[ny][nx] == 0 and not visited[ny][nx]:
                                visited[ny][nx] = True
                                q.append((ny, nx))
    ascii_map = "\n".join("".join("#" if c else "." for c in row) for row in grid)
    return {"ascii_map": ascii_map, "open_ratio": round(open_tiles / (width * height), 4), "regions": regions}


@capability_tool({
    "tool_id": "game.world.astar_navgrid",
    "name": "8-Directional Octile Tilemap Pathfinder",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "world_generation",
    "description": "Find shortest 8-directional path on a game tilemap using octile heuristic without corner-cutting through walls.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Octile 8-neighbor A* pathfinding"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["grid", "start", "goal"],
        "properties": {
            "grid": {"type": "array", "items": {"type": "array", "items": {"type": "integer"}}},
            "start": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2},
            "goal": {"type": "array", "items": {"type": "integer"}, "minItems": 2, "maxItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["found", "path", "distance"],
        "properties": {"found": {"type": "boolean"}, "path": {"type": "array"}, "distance": {"type": ["number", "null"]}},
    },
})
def astar_navgrid(grid: list[list[int]], start: list[int], goal: list[int]) -> dict[str, Any]:
    rows, cols = len(grid), len(grid[0])
    sr, sc = start
    gr, gc = goal
    if grid[sr][sc] != 0 or grid[gr][gc] != 0:
        return {"found": False, "path": [], "distance": None}

    def h(r: int, c: int) -> float:
        dr, dc = abs(r - gr), abs(c - gc)
        return max(dr, dc) + (math.sqrt(2.0) - 1.0) * min(dr, dc)

    pq: list[tuple[float, float, tuple[int, int]]] = [(h(sr, sc), 0.0, (sr, sc))]
    g_map: dict[tuple[int, int], float] = {(sr, sc): 0.0}
    parent: dict[tuple[int, int], tuple[int, int] | None] = {(sr, sc): None}
    dirs = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, math.sqrt(2)), (-1, 1, math.sqrt(2)), (1, -1, math.sqrt(2)), (1, 1, math.sqrt(2))]

    while pq:
        _, g, cur = heapq.heappop(pq)
        if cur == (gr, gc):
            path = []
            node: tuple[int, int] | None = cur
            while node is not None:
                path.append([node[0], node[1]])
                node = parent[node]
            path.reverse()
            return {"found": True, "path": path, "distance": round(g, 4)}
        if g > g_map.get(cur, float("inf")):
            continue
        r, c = cur
        for dr, dc, step in dirs:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < rows and 0 <= nc < cols) or grid[nr][nc] != 0:
                continue
            if dr != 0 and dc != 0 and (grid[r + dr][c] != 0 or grid[r][c + dc] != 0):
                continue
            ng = g + step
            if ng < g_map.get((nr, nc), float("inf")):
                g_map[(nr, nc)] = ng
                parent[(nr, nc)] = cur
                heapq.heappush(pq, (ng + h(nr, nc), ng, (nr, nc)))
    return {"found": False, "path": [], "distance": None}


@capability_tool({
    "tool_id": "game.gameplay.xp_progression_curve",
    "name": "RPG XP & Level Progression Curve Generator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Generate level-by-level XP requirements and cumulative totals using polynomial or exponential RPG scaling.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["RPG progression curve balancing"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["max_level", "base_xp"],
        "properties": {
            "max_level": {"type": "integer", "minimum": 2, "maximum": 100},
            "base_xp": {"type": "number", "exclusiveMinimum": 0},
            "exponent": {"type": "number", "minimum": 1.0, "maximum": 3.5},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["levels", "total_xp_to_max"],
        "properties": {"levels": {"type": "array"}, "total_xp_to_max": {"type": "integer"}},
    },
})
def xp_progression_curve(max_level: int, base_xp: float = 100.0, exponent: float = 1.6) -> dict[str, Any]:
    levels = []
    cum = 0
    for lvl in range(1, max_level):
        req = int(round(base_xp * (lvl ** exponent)))
        cum += req
        levels.append({"from_level": lvl, "to_level": lvl + 1, "xp_required": req, "cumulative_xp": cum})
    return {"levels": levels, "total_xp_to_max": cum}


@capability_tool({
    "tool_id": "game.gameplay.dialogue_tree_validate",
    "name": "Branching Dialogue Graph Validator",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "gameplay_systems",
    "description": "Audit a game dialogue graph from a start node for broken choice targets and unreachable orphan nodes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Graph reachability for narrative systems"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["start_node", "nodes"],
        "properties": {
            "start_node": {"type": "string"},
            "nodes": {"type": "object", "additionalProperties": {"type": "array", "items": {"type": "string"}}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["valid", "unreachable_nodes", "broken_targets"],
        "properties": {"valid": {"type": "boolean"}, "unreachable_nodes": {"type": "array"}, "broken_targets": {"type": "array"}},
    },
})
def dialogue_tree_validate(start_node: str, nodes: dict[str, list[str]]) -> dict[str, Any]:
    if start_node not in nodes:
        return {"valid": False, "unreachable_nodes": list(nodes.keys()), "broken_targets": [start_node]}
    seen = {start_node}
    q = deque([start_node])
    broken: list[str] = []
    while q:
        cur = q.popleft()
        for nxt in nodes.get(cur, []):
            if nxt not in nodes:
                broken.append(f"{cur}->{nxt}")
            elif nxt not in seen:
                seen.add(nxt)
                q.append(nxt)
    unreach = sorted(set(nodes.keys()) - seen)
    return {"valid": not unreach and not broken, "unreachable_nodes": unreach, "broken_targets": broken}


@capability_tool({
    "tool_id": "game.roblox.datastore_budget",
    "name": "Roblox DataStore Request & Key-Size Budgeter",
    "version": "1.0.0",
    "category": "game_development",
    "subcategory": "roblox_tools",
    "description": "Compute Roblox DataStoreService per-minute request budgets (60 + 10*players) vs autosave demand and 4MB key utilization.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Roblox DataStore Service Limits"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["players_per_server", "autosave_interval_sec", "avg_payload_kb"],
        "properties": {
            "players_per_server": {"type": "integer", "minimum": 1, "maximum": 700},
            "autosave_interval_sec": {"type": "number", "exclusiveMinimum": 0},
            "avg_payload_kb": {"type": "number", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["budget_rpm", "estimated_rpm", "within_budget", "key_limit_utilization_pct"],
        "properties": {
            "budget_rpm": {"type": "integer"},
            "estimated_rpm": {"type": "number"},
            "within_budget": {"type": "boolean"},
            "key_limit_utilization_pct": {"type": "number"},
        },
    },
})
def roblox_datastore_budget(
    players_per_server: int, autosave_interval_sec: float, avg_payload_kb: float
) -> dict[str, Any]:
    budget_rpm = 60 + 10 * players_per_server
    est_rpm = players_per_server * (60.0 / autosave_interval_sec)
    key_util = (avg_payload_kb / 4096.0) * 100.0
    return {
        "budget_rpm": budget_rpm,
        "estimated_rpm": round(est_rpm, 2),
        "within_budget": est_rpm <= budget_rpm * 0.8 and key_util < 100.0,
        "key_limit_utilization_pct": round(key_util, 3),
    }
