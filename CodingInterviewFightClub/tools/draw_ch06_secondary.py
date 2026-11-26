#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 06
(Graphs) using tools/figkit.py.
"""
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import figkit

OUT_L = ROOT / "src" / "figures"
OUT_D = ROOT / "src" / "figures" / "dark"
W = 800


def wrap_svg(theme: dict, H: int, title: str, subtitle: str, body: list[str]) -> str:
    t = dict(theme)
    if t.get("is_dark"):
        t["frame_fill"] = "#121724"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'shape-rendering="geometricPrecision" text-rendering="geometricPrecision" role="img" aria-label="{escape(title)}">',
        figkit.style(t),
        f'  <rect class="frame" x="1" y="1" width="{W-2}" height="{H-2}" rx="12"/>',
        f'  <text class="title" x="28" y="34">{escape(title)}</text>',
        f'  <text class="sub" x="28" y="54">{escape(subtitle)}</text>',
        f'  <line class="hair" x1="28" y1="66" x2="{W-28}" y2="66"/>',
    ]
    parts.extend(body)
    parts.append("</svg>")
    return "\n".join(parts)


def write_pair(name: str, H: int, title: str, subtitle: str, body: list[str]):
    OUT_L.mkdir(parents=True, exist_ok=True)
    OUT_D.mkdir(parents=True, exist_ok=True)
    (OUT_L / f"{name}.svg").write_text(wrap_svg(figkit.LIGHT, H, title, subtitle, body), encoding="utf-8")
    (OUT_D / f"{name}.svg").write_text(wrap_svg(figkit.DARK, H, title, subtitle, body), encoding="utf-8")


def arrow(x1, y1, x2, y2, tone="wire", dash=False):
    import math
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    ex, ey = x2 - ux * 6.5, y2 - uy * 6.5
    nx, ny = -uy, ux
    h = 8.5
    p1 = (x2, y2)
    p2 = (x2 - ux * h + nx * (h * 0.42), y2 - uy * h + ny * (h * 0.42))
    p3 = (x2 - ux * (h * 0.72), y2 - uy * (h * 0.72))
    p4 = (x2 - ux * h - nx * (h * 0.42), y2 - uy * h - ny * (h * 0.42))
    pts = " ".join(f"{px:.1f},{py:.1f}" for px, py in (p1, p2, p3, p4))
    d_attr = ' stroke-dasharray="5 4"' if dash else ""
    return (
        f'  <line x1="{x1:.1f}" y1="{y1:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" '
        f'class="w-{tone}" stroke-width="1.8"{d_attr}/>\n'
        f'  <polygon points="{pts}" class="a-{tone}"/>'
    )


def gen_word_ladder_trace():
    H = 380
    b = []
    # Level headers
    levels = [
        ("Level 1", 92, "t-blue"),
        ("Level 2", 242, "t-teal"),
        ("Level 3", 392, "t-purple"),
        ("Level 4", 542, "t-amber"),
        ("Level 5", 692, "t-green"),
    ]
    for lbl, cx, cls in levels:
        b.append(f'  <text class="monob {cls}" x="{cx}" y="94" text-anchor="middle">{lbl}</text>')
        b.append(f'  <line class="hair" x1="{cx-52}" y1="102" x2="{cx+52}" y2="102"/>')

    # Nodes: (x, y, text, tone)
    nodes = {
        "hit": (46, 152, "c-blue"),
        "hot": (196, 152, "c-teal"),
        "dot": (346, 118, "c-purple"),
        "lot": (346, 186, "c-purple"),
        "dog": (496, 118, "c-amber"),
        "log": (496, 186, "c-amber"),
        "cog": (646, 152, "c-green"),
    }
    w, h = 92, 42
    # Edges
    edges = [
        ("hit", "hot", "blue", False),
        ("hot", "dot", "teal", False),
        ("hot", "lot", "teal", False),
        ("dot", "dog", "purple", False),
        ("lot", "log", "purple", False),
        ("dog", "cog", "green", False),
        ("log", "cog", "wire", True),
    ]
    for u, v, tone, dash in edges:
        x1, y1, _ = nodes[u]
        x2, y2, _ = nodes[v]
        b.append(arrow(x1 + w, y1 + h / 2, x2, y2 + h / 2, tone=tone, dash=dash))

    for word, (x, y, cls) in nodes.items():
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="{y + 26}" text-anchor="middle">{word}</text>')

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="256" width="744" height="98" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="282">BFS Shortest-Path &amp; Eager-Removal Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="306">1. Queue expands in non-decreasing level order: 1 -&gt; 2 -&gt; 3 -&gt; 4 -&gt; 5 (first hit on cog is optimal).</text>')
    b.append('  <text class="mono muted" x="46" y="328">2. wordSet.remove(w) on enqueue prunes cross-edges (dot-lot, dog-log) and redundant target visits.</text>')

    write_pair(
        "ch06_word_ladder_trace",
        H,
        "Word Ladder: BFS Level-by-Level Frontier Expansion",
        "Tracing beginWord = \"hit\" to endWord = \"cog\" across five unweighted BFS layers",
        b,
    )


def gen_course_schedule_ii_trace():
    H = 390
    b = []
    # Left panel: DAG
    b.append('  <text class="monob t-blue" x="28" y="92">1. Prerequisite DAG (preReq -&gt; course)</text>')
    coords = {
        0: (78, 186, "c-green", "in=0"),
        1: (182, 134, "c-blue", "in=1"),
        2: (182, 238, "c-blue", "in=1"),
        3: (286, 186, "c-purple", "in=2"),
    }
    dag_edges = [(0, 1), (0, 2), (1, 3), (2, 3)]
    for u, v in dag_edges:
        x1, y1, _, _ = coords[u]
        x2, y2, _, _ = coords[v]
        import math
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        r = 25
        b.append(arrow(x1 + dx / d * r, y1 + dy / d * r, x2 - dx / d * r, y2 - dy / d * r, tone="wire"))

    for cid, (cx, cy, cls, deg) in coords.items():
        b.append(f'  <circle cx="{cx}" cy="{cy}" r="24" class="{cls}"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{cid}</text>')
        b.append(f'  <text class="small muted" x="{cx}" y="{cy + 40}" text-anchor="middle">{deg}</text>')

    # Right panel: Step-by-step state table
    rx = 356
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Kahn Queue &amp; In-Degree Decay</text>')
    headers = [("Step", rx), ("Pop", rx + 58), ("inDegree [0,1,2,3]", rx + 114), ("Queue / Result", rx + 264)]
    for htxt, hx in headers:
        b.append(f'  <text class="monob muted" x="{hx}" y="118">{htxt}</text>')
    b.append(f'  <line class="hair" x1="{rx}" y1="126" x2="772" y2="126"/>')

    rows = [
        ("Init", "-", "[0, 1, 1, 2]", "Q:[0]  R:[]", "c-gray"),
        ("1", "0", "[0, 0, 0, 2]", "Q:[1,2] R:[0]", "c-green"),
        ("2", "1", "[0, 0, 0, 1]", "Q:[2]  R:[0,1]", "c-blue"),
        ("3", "2", "[0, 0, 0, 0]", "Q:[3]  R:[0,1,2]", "c-blue"),
        ("4", "3", "[0, 0, 0, 0]", "Q:[]   R:[0,1,2,3]", "c-purple"),
    ]
    for idx, (st, pop, degs, qr, cls) in enumerate(rows):
        y = 136 + idx * 32
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="416" height="26" rx="5"/>')
        b.append(f'  <text class="mono" x="{rx + 8}" y="{y + 17}">{st}</text>')
        b.append(f'  <text class="monob" x="{rx + 64}" y="{y + 17}">{pop}</text>')
        b.append(f'  <text class="mono" x="{rx + 114}" y="{y + 17}">{degs}</text>')
        b.append(f'  <text class="mono" x="{rx + 264}" y="{y + 17}">{qr}</text>')

    # Bottom callout
    b.append('  <rect class="c-teal" x="28" y="308" width="744" height="58" rx="9"/>')
    b.append('  <text class="monob t-teal" x="46" y="332">Cycle Detection Invariant: valid order exists iff |result| == numCourses</text>')
    b.append('  <text class="mono muted" x="46" y="352">Any vertex in or downstream of a directed cycle retains inDegree &gt;= 1 and never enters the queue.</text>')

    write_pair(
        "ch06_course_schedule_ii_trace",
        H,
        "Course Schedule II: Kahn's Algorithm In-Degree Decay",
        "Zero-in-degree frontier resolution on numCourses = 4, prerequisites = [[1,0],[2,0],[3,1],[3,2]]",
        b,
    )


def gen_network_delay_time_trace():
    H = 390
    b = []
    # Left panel: Weighted directed graph
    b.append('  <text class="monob t-blue" x="28" y="92">1. Weighted Graph (Source k = 2)</text>')
    coords = {
        2: (166, 128, "c-green", "d=0"),
        1: (78, 224, "c-blue", "d=1"),
        3: (254, 224, "c-blue", "d=1"),
        4: (254, 316, "c-purple", "d=2"),
    }
    edges = [
        (2, 1, "w=1", 104, 166),
        (2, 3, "w=1", 226, 166),
        (3, 4, "w=1", 274, 274),
    ]
    import math
    for u, v, wlbl, lx, ly in edges:
        x1, y1, _, _ = coords[u]
        x2, y2, _, _ = coords[v]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        r = 23
        b.append(arrow(x1 + dx / d * r, y1 + dy / d * r, x2 - dx / d * r, y2 - dy / d * r, tone="teal"))
        b.append(f'  <text class="monob t-teal" x="{lx}" y="{ly}" text-anchor="middle">{wlbl}</text>')

    for nid, (cx, cy, cls, dlbl) in coords.items():
        b.append(f'  <circle cx="{cx}" cy="{cy}" r="22" class="{cls}"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{nid}</text>')
        b.append(f'  <text class="small muted" x="{cx + 34}" y="{cy + 5}">{dlbl}</text>')

    # Right panel: Priority Queue & dist table
    rx = 340
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Min-Heap Pop &amp; Relaxation Trace</text>')
    b.append(f'  <text class="monob muted" x="{rx}" y="118">Pop (t, u)</text>')
    b.append(f'  <text class="monob muted" x="{rx + 110}" y="118">dist[1..4]</text>')
    b.append(f'  <text class="monob muted" x="{rx + 250}" y="118">Action / Heap</text>')
    b.append(f'  <line class="hair" x1="{rx}" y1="126" x2="772" y2="126"/>')

    rows = [
        ("Init", "[INF, 0, INF, INF]", "PQ: [(0,2)]", "c-gray"),
        ("(0, 2)", "[1, 0, 1, INF]", "Relax 1,3 -> PQ:[(1,1),(1,3)]", "c-green"),
        ("(1, 1)", "[1, 0, 1, INF]", "No outgoing edges", "c-blue"),
        ("(1, 3)", "[1, 0, 1, 2]", "Relax 4 -> PQ:[(2,4)]", "c-blue"),
        ("(2, 4)", "[1, 0, 1, 2]", "All 4 settled; maxDelay = 2", "c-purple"),
    ]
    for idx, (pop, dists, act, cls) in enumerate(rows):
        y = 136 + idx * 34
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="432" height="28" rx="5"/>')
        b.append(f'  <text class="monob" x="{rx + 8}" y="{y + 18}">{pop}</text>')
        b.append(f'  <text class="mono" x="{rx + 106}" y="{y + 18}">{dists}</text>')
        b.append(f'  <text class="small" x="{rx + 250}" y="{y + 18}">{escape(act)}</text>')

    # Bottom right invariant box
    b.append(f'  <rect class="c-amber" x="{rx}" y="314" width="432" height="54" rx="8"/>')
    b.append(f'  <text class="monob t-amber" x="{rx + 12}" y="336">Lazy Deletion: skip popped (t, u) if t &gt; dist[u]</text>')
    b.append(f'  <text class="small muted" x="{rx + 12}" y="356">Non-negative weights ensure first settled pop equals optimal dist[u].</text>')

    write_pair(
        "ch06_network_delay_time_trace",
        H,
        "Network Delay Time: Dijkstra Priority-Queue Relaxation",
        "Settling vertices in non-decreasing distance order from source k = 2 (maxDelay = 2)",
        b,
    )


def gen_min_cost_points_trace():
    H = 390
    b = []
    # Left panel: Geometric MST
    b.append('  <text class="monob t-blue" x="28" y="92">1. Manhattan MST on 5 Points</text>')
    pts = {
        0: (68, 286, "P0 (0,0)"),
        1: (132, 232, "P1 (2,2)"),
        2: (164, 126, "P2 (3,10)"),
        3: (224, 232, "P3 (5,2)"),
        4: (278, 286, "P4 (7,0)"),
    }
    # MST edges
    mst_edges = [
        (1, 3, "3", 178, 224, "green", False),
        (0, 1, "4", 92, 252, "green", False),
        (3, 4, "4", 262, 252, "green", False),
        (1, 2, "9", 132, 178, "green", False),
        (0, 3, "7 (skip)", 148, 276, "red", True),
    ]
    for u, v, lbl, lx, ly, tone, dash in mst_edges:
        x1, y1, _ = pts[u]
        x2, y2, _ = pts[v]
        d_attr = ' stroke-dasharray="5 4"' if dash else ""
        b.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="w-{tone}" stroke-width="2.2"{d_attr}/>')
        b.append(f'  <text class="monob t-{tone}" x="{lx}" y="{ly}" text-anchor="middle">{lbl}</text>')

    for pid, (px, py, plbl) in pts.items():
        b.append(f'  <circle cx="{px}" cy="{py}" r="12" class="c-blue"/>')
        b.append(f'  <text class="small" x="{px}" y="{py + 4}" text-anchor="middle">{pid}</text>')
        dy = -16 if pid == 2 else 26
        b.append(f'  <text class="small muted" x="{px}" y="{py + dy}" text-anchor="middle">{plbl}</text>')

    # Right panel: Sorted edge stream + DSU forest
    rx = 342
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Kruskal Sorted Edges &amp; Union-Find</text>')
    b.append(f'  <text class="monob muted" x="{rx}" y="118">Edge (w)</text>')
    b.append(f'  <text class="monob muted" x="{rx + 102}" y="118">Decision</text>')
    b.append(f'  <text class="monob muted" x="{rx + 206}" y="118">Components / Cost</text>')
    b.append(f'  <line class="hair" x1="{rx}" y1="126" x2="772" y2="126"/>')

    rows = [
        ("P1-P3 (3)", "ACCEPT", "{0},{1,3},{2},{4}  c=3", "c-green"),
        ("P0-P1 (4)", "ACCEPT", "{0,1,3},{2},{4}    c=7", "c-green"),
        ("P3-P4 (4)", "ACCEPT", "{0,1,3,4},{2}     c=11", "c-green"),
        ("P0-P3 (7)", "SKIP", "Same root -> cycle", "c-red"),
        ("P1-P2 (9)", "ACCEPT", "{0,1,2,3,4}       c=20", "c-purple"),
    ]
    for idx, (edg, dec, comp, cls) in enumerate(rows):
        y = 136 + idx * 34
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="430" height="28" rx="5"/>')
        b.append(f'  <text class="monob" x="{rx + 8}" y="{y + 18}">{edg}</text>')
        b.append(f'  <text class="monob" x="{rx + 102}" y="{y + 18}">{dec}</text>')
        b.append(f'  <text class="mono" x="{rx + 206}" y="{y + 18}">{comp}</text>')

    b.append(f'  <rect class="c-teal" x="{rx}" y="314" width="430" height="54" rx="8"/>')
    b.append(f'  <text class="monob t-teal" x="{rx + 12}" y="336">Stop Early at n - 1 = 4 Accepted Edges</text>')
    b.append(f'  <text class="small muted" x="{rx + 12}" y="356">Cut property guarantees each accepted edge is MST-optimal.</text>')

    write_pair(
        "ch06_min_cost_to_connect_all_points_trace",
        H,
        "Min Cost to Connect All Points: Kruskal MST & Disjoint-Set Forest",
        "Greedy acceptance of non-cyclic Manhattan edges until n - 1 = 4 edges span all 5 points",
        b,
    )


def gen_scc_trace():
    H = 390
    b = []
    # Left panel: Pass 1 on G
    b.append('  <text class="monob t-blue" x="28" y="92">1. Pass 1: DFS on Original Graph G</text>')
    g_nodes = {
        0: (72, 148, "c-blue"),
        2: (158, 148, "c-blue"),
        1: (115, 224, "c-blue"),
        3: (242, 148, "c-amber"),
        4: (322, 148, "c-purple"),
    }
    import math
    for u, v in [(0, 2), (2, 1), (1, 0), (2, 3), (3, 4)]:
        x1, y1, _ = g_nodes[u]
        x2, y2, _ = g_nodes[v]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        r = 21
        b.append(arrow(x1 + dx / d * r, y1 + dy / d * r, x2 - dx / d * r, y2 - dy / d * r, tone="wire"))

    for nid, (cx, cy, cls) in g_nodes.items():
        b.append(f'  <circle cx="{cx}" cy="{cy}" r="20" class="{cls}"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{nid}</text>')

    # Finish order stack box
    b.append('  <rect class="c-gray" x="28" y="266" width="328" height="96" rx="9"/>')
    b.append('  <text class="monob t-blue" x="44" y="290">Finish-Order Stack (bottom -&gt; top)</text>')
    stack_vals = ["4", "3", "1", "2", "0"]
    for i, sv in enumerate(stack_vals):
        sx = 44 + i * 60
        cls = "c-green" if sv == "0" else "c-blue"
        b.append(f'  <rect class="{cls}" x="{sx}" y="304" width="48" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{sx + 24}" y="324" text-anchor="middle">{sv}</text>')
    b.append('  <text class="small muted" x="308" y="352" text-anchor="middle">top (pop first)</text>')

    # Right panel: Pass 2 on G^T
    rx = 390
    b.append(f'  <text class="monob t-teal" x="{rx}" y="92">2. Pass 2: DFS on Transpose G^T</text>')
    # SCC containers
    b.append(f'  <rect class="c-blue" x="{rx}" y="114" width="166" height="134" rx="10"/>')
    b.append(f'  <text class="monob t-blue" x="{rx + 83}" y="134" text-anchor="middle">SCC 1: {{0, 1, 2}}</text>')
    b.append(f'  <text class="small muted" x="{rx + 83}" y="238" text-anchor="middle">sink in G^T (trapped)</text>')

    t_nodes = {
        0: (rx + 42, 168),
        2: (rx + 124, 168),
        1: (rx + 83, 212),
    }
    for u, v in [(2, 0), (1, 2), (0, 1)]:
        x1, y1 = t_nodes[u]
        x2, y2 = t_nodes[v]
        dx, dy = x2 - x1, y2 - y1
        d = math.hypot(dx, dy)
        r = 16
        b.append(arrow(x1 + dx / d * r, y1 + dy / d * r, x2 - dx / d * r, y2 - dy / d * r, tone="blue"))
    for nid, (cx, cy) in t_nodes.items():
        b.append(f'  <circle cx="{cx}" cy="{cy}" r="15" class="m-blue"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 4}" text-anchor="middle">{nid}</text>')

    # SCC 2 and SCC 3
    b.append(f'  <rect class="c-amber" x="{rx + 204}" y="142" width="76" height="68" rx="10"/>')
    b.append(f'  <text class="monob t-amber" x="{rx + 242}" y="168" text-anchor="middle">SCC 2</text>')
    b.append(f'  <text class="monob" x="{rx + 242}" y="192" text-anchor="middle">{{3}}</text>')

    b.append(f'  <rect class="c-purple" x="{rx + 312}" y="142" width="70" height="68" rx="10"/>')
    b.append(f'  <text class="monob t-purple" x="{rx + 347}" y="168" text-anchor="middle">SCC 3</text>')
    b.append(f'  <text class="monob" x="{rx + 347}" y="192" text-anchor="middle">{{4}}</text>')

    # Reversed cross-component edges: 3 -> 2 and 4 -> 3
    b.append(arrow(rx + 204, 176, rx + 166, 176, tone="teal"))
    b.append(arrow(rx + 312, 176, rx + 280, 176, tone="teal"))

    # Bottom right explanation
    b.append(f'  <rect class="c-teal" x="{rx}" y="266" width="382" height="96" rx="9"/>')
    b.append(f'  <text class="monob t-teal" x="{rx + 14}" y="290">Why Reversing Edges Isolates SCCs</text>')
    b.append(f'  <text class="small muted" x="{rx + 14}" y="314">1. Pop 0: DFS in G^T visits {{0,1,2}} (no outgoing cross-edges).</text>')
    b.append(f'  <text class="small muted" x="{rx + 14}" y="334">2. Pop 3: edge 3-&gt;2 hits visited SCC 1, isolating {{3}}.</text>')
    b.append(f'  <text class="small muted" x="{rx + 14}" y="354">3. Pop 4: edge 4-&gt;3 hits visited SCC 2, isolating {{4}}.</text>')

    write_pair(
        "ch06_strongly_connected_components_trace",
        H,
        "Strongly Connected Components: Kosaraju Two-Pass Condensation",
        "Pass 1 finish-order stack identifies source SCCs; Pass 2 on G^T traps each DFS inside one SCC",
        b,
    )


def main():
    gen_word_ladder_trace()
    gen_course_schedule_ii_trace()
    gen_network_delay_time_trace()
    gen_min_cost_points_trace()
    gen_scc_trace()
    print("Generated 5 Light + Dark secondary SVG pairs for Chapter 06.")


if __name__ == "__main__":
    main()
