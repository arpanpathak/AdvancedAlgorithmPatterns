#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 17
(Advanced Graphs) using tools/figkit.py.
"""
import math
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


def gen_max_flow_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Network: 0->1 (3), 0->2 (2), 1->2 (1), 1->3 (2), 2->3 (3)   |   source = 0, sink = 3</text>')

    # Header bar
    cols = [("BFS Pass", 28), ("Shortest Path", 132), ("Bottleneck", 272), ("Residual Updates (fwd / rev)", 378), ("Total Flow", 674)]
    b.append('  <rect class="c-gray" x="28" y="106" width="744" height="28" rx="6"/>')
    for text, x in cols:
        b.append(f'  <text class="monob muted" x="{x + 6}" y="125">{text}</text>')

    rows = [
        ("Pass 1", "0 -> 1 -> 3", "min(3,2) = 2", "0->1: 1 (rev 2), 1->3: 0 (rev 2)", "2", "c-blue", "t-blue"),
        ("Pass 2", "0 -> 2 -> 3", "min(2,3) = 2", "0->2: 0 (rev 2), 2->3: 1 (rev 2)", "4", "c-teal", "t-teal"),
        ("Pass 3", "0 -> 1 -> 2 -> 3", "min(1,1,1) = 1", "0->1: 0, 1->2: 0, 2->3: 0 (rev +1)", "5", "c-green", "t-green"),
        ("Pass 4", "BFS(0) = {0}", "0 (halt)", "All outgoing edges from {0} saturated", "5 (max)", "c-amber", "t-amber"),
    ]

    for idx, (step, path, bn, upd, tot, cls, tone) in enumerate(rows):
        ry = 142 + idx * 44
        b.append(f'  <rect class="{cls}" x="28" y="{ry}" width="744" height="36" rx="7" opacity="0.55"/>')
        b.append(f'  <text class="monob {tone}" x="36" y="{ry + 23}">{step}</text>')
        b.append(f'  <text class="monob" x="138" y="{ry + 23}">{escape(path)}</text>')
        b.append(f'  <text class="mono" x="278" y="{ry + 23}">{escape(bn)}</text>')
        b.append(f'  <text class="small" x="384" y="{ry + 23}">{escape(upd)}</text>')
        b.append(f'  <text class="monob {tone}" x="680" y="{ry + 23}">{escape(tot)}</text>')

    # Bottom invariant panel: Max-Flow Min-Cut certificate
    b.append('  <rect class="c-purple" x="28" y="330" width="744" height="88" rx="10"/>')
    b.append('  <text class="monob t-purple" x="44" y="354">Max-Flow Min-Cut Optimality Certificate &amp; Reverse-Edge Role</text>')
    b.append('  <text class="small" x="44" y="376">Final BFS reachability defines cut S = {0}, T = {1, 2, 3}. Forward capacity across (S, T) is cap(0->1) + cap(0->2) = 3 + 2 = 5.</text>')
    b.append('  <text class="monob t-blue" x="44" y="398">Because flow(5) == cut(5), no augmenting path can exist; reverse edges guarantee earlier choices stay reversible.</text>')

    write_pair(
        "ch17_max_flow_edmonds_karp_trace",
        H,
        "Max Flow (Edmonds-Karp): BFS Augmenting Paths and Residual Updates",
        "Non-decreasing path lengths across iterations with forward depletion, reverse capacity, and cut certificate",
        b,
    )


def gen_tsp_held_karp_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="90">3-City Graph: d(0,1) = 10, d(0,2) = 15, d(1,2) = 35  (symmetric)   |   startCity = 0</text>')

    # Stage 1: |mask| = 1
    b.append('  <text class="monob muted" x="28" y="122">|mask| = 1 (Base)</text>')
    b.append('  <rect class="c-blue" x="28" y="132" width="142" height="58" rx="9"/>')
    b.append('  <text class="monob t-blue" x="99" y="154" text-anchor="middle">mask = 001 {0}</text>')
    b.append('  <text class="mono" x="99" y="176" text-anchor="middle">cost[001][0] = 0</text>')

    # Stage 2: |mask| = 2
    b.append('  <text class="monob muted" x="218" y="122">|mask| = 2 (1 step)</text>')
    b.append('  <rect class="c-teal" x="218" y="132" width="166" height="58" rx="9"/>')
    b.append('  <text class="monob t-teal" x="301" y="154" text-anchor="middle">mask = 011 {0,1}</text>')
    b.append('  <text class="mono" x="301" y="176" text-anchor="middle">cost[011][1] = 10</text>')

    b.append('  <rect class="c-teal" x="218" y="218" width="166" height="58" rx="9"/>')
    b.append('  <text class="monob t-teal" x="301" y="240" text-anchor="middle">mask = 101 {0,2}</text>')
    b.append('  <text class="mono" x="301" y="262" text-anchor="middle">cost[101][2] = 15</text>')

    # Stage 3: |mask| = 3
    b.append('  <text class="monob muted" x="434" y="122">|mask| = 3 (All visited)</text>')
    b.append('  <rect class="c-purple" x="434" y="132" width="174" height="58" rx="9"/>')
    b.append('  <text class="monob t-purple" x="521" y="154" text-anchor="middle">mask = 111, end = 2</text>')
    b.append('  <text class="mono" x="521" y="176" text-anchor="middle">10 + d(1,2) = 45</text>')

    b.append('  <rect class="c-purple" x="434" y="218" width="174" height="58" rx="9"/>')
    b.append('  <text class="monob t-purple" x="521" y="240" text-anchor="middle">mask = 111, end = 1</text>')
    b.append('  <text class="mono" x="521" y="262" text-anchor="middle">15 + d(2,1) = 50</text>')

    # Stage 4: Close cycle
    b.append('  <text class="monob muted" x="648" y="122">Close Cycle</text>')
    b.append('  <rect class="c-green" x="648" y="168" width="124" height="72" rx="9"/>')
    b.append('  <text class="monob t-green" x="710" y="192" text-anchor="middle">Tour = 60</text>')
    b.append('  <text class="small" x="710" y="211" text-anchor="middle">45 + d(2,0)=15</text>')
    b.append('  <text class="small" x="710" y="228" text-anchor="middle">50 + d(1,0)=10</text>')

    # Arrows
    b.append(arrow(170, 161, 218, 161, "blue"))
    b.append('  <text class="small t-blue" x="194" y="153" text-anchor="middle">+10</text>')
    b.append(arrow(170, 178, 218, 240, "blue"))
    b.append('  <text class="small t-blue" x="182" y="224" text-anchor="middle">+15</text>')

    b.append(arrow(384, 161, 434, 161, "teal"))
    b.append('  <text class="small t-teal" x="409" y="153" text-anchor="middle">+35</text>')
    b.append(arrow(384, 247, 434, 247, "teal"))
    b.append('  <text class="small t-teal" x="409" y="239" text-anchor="middle">+35</text>')

    b.append(arrow(608, 161, 648, 192, "green"))
    b.append(arrow(608, 247, 648, 216, "green"))

    # Bottom explanation box
    b.append('  <rect class="c-gray" x="28" y="314" width="744" height="102" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="338">Bitmask Compression Invariant: Why Order Inside mask Does Not Matter</text>')
    b.append('  <text class="small" x="44" y="360">Any two partial paths visiting the same subset mask and ending at currentCity face the exact same unvisited cities.</text>')
    b.append('  <text class="small" x="44" y="380">Iterating mask from 1 to (1 &lt;&lt; n) - 1 guarantees visitedBefore = mask ^ (1 &lt;&lt; c) &lt; mask is finalized before mask is read.</text>')
    b.append('  <text class="monob t-purple" x="44" y="402">State count: n * 2^n   |   Transitions per state: O(n)   |   Total time: O(n^2 * 2^n) vs O(n!)</text>')

    write_pair(
        "ch17_travelling_salesman_held_karp_trace",
        H,
        "Travelling Salesman (Held-Karp): Subset Bitmask Transition Lattice",
        "Expanding visited subsets in increasing bitmask order and closing the minimum-cost Hamiltonian cycle",
        b,
    )


def gen_bellman_ford_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="90">Graph: V = 4, source = 0  |  Edges: (0,1,4), (0,2,5), (1,2,-3), (2,3,4), (3,1,-6)</text>')

    cols = [("Pass", 28), ("dist[0]", 138), ("dist[1]", 214), ("dist[2]", 290), ("dist[3]", 366), ("Relaxations Triggered", 448)]
    b.append('  <rect class="c-gray" x="28" y="106" width="744" height="28" rx="6"/>')
    for text, x in cols:
        b.append(f'  <text class="monob muted" x="{x + 6}" y="125">{text}</text>')

    rows = [
        ("Init", "0", "INF", "INF", "INF", "Source initialized to 0; others INF", "c-gray", "muted"),
        ("Pass 1", "0", "-1", "1", "5", "0->1(4), 1->2(1), 2->3(5), 3->1(-1)", "c-blue", "t-blue"),
        ("Pass 2", "0", "-6", "-4", "0", "1->2(-4), 2->3(0), 3->1(-6)", "c-teal", "t-teal"),
        ("Pass 3 (V-1)", "0", "-11", "-9", "-5", "1->2(-9), 2->3(-5), 3->1(-11)", "c-purple", "t-purple"),
        ("Pass 4 (V)", "0", "-11", "-14*", "-5", "1->2 relaxes -11-3 = -14 < -9 -> CYCLE", "c-red", "t-red"),
    ]

    for idx, (p, d0, d1, d2, d3, note, cls, tone) in enumerate(rows):
        ry = 142 + idx * 40
        b.append(f'  <rect class="{cls}" x="28" y="{ry}" width="744" height="33" rx="6" opacity="0.55"/>')
        b.append(f'  <text class="monob {tone}" x="34" y="{ry + 21}">{p}</text>')
        b.append(f'  <text class="mono" x="144" y="{ry + 21}">{d0}</text>')
        b.append(f'  <text class="mono" x="220" y="{ry + 21}">{d1}</text>')
        b.append(f'  <text class="mono" x="296" y="{ry + 21}">{d2}</text>')
        b.append(f'  <text class="mono" x="372" y="{ry + 21}">{d3}</text>')
        b.append(f'  <text class="small" x="454" y="{ry + 21}">{escape(note)}</text>')

    # Bottom negative cycle diagnostic box
    b.append('  <rect class="c-red" x="28" y="352" width="744" height="68" rx="10"/>')
    b.append('  <text class="monob t-red" x="44" y="376">Why the V-th Pass Detects Reachable Negative Cycles</text>')
    b.append('  <text class="small" x="44" y="397">Every simple path has at most V-1 = 3 edges. Any relaxation on Pass 4 proves a walk of >= 4 edges (a cycle)</text>')
    b.append('  <text class="monob t-red" x="44" y="414">has strictly negative weight: cycle 1 -> 2 -> 3 -> 1 sums to (-3) + 4 + (-6) = -5 &lt; 0.</text>')

    write_pair(
        "ch17_bellman_ford_trace",
        H,
        "Bellman-Ford: Pass-by-Pass Relaxation and Negative-Cycle Detection",
        "After V-1 = 3 passes, simple paths converge; continued relaxation on Pass 4 exposes cycle 1->2->3->1",
        b,
    )


def gen_critical_connections_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="90">DFS Tree on n = 4, edges = [[0,1], [1,2], [2,0], [1,3]]  |  root = 0</text>')

    # Left panel: DFS tree with label/low badges
    # Node positions: 0 at (150, 145), 1 at (150, 225), 2 at (85, 305), 3 at (225, 305)
    nodes = [
        (0, 150, 145, "0", "lbl=0, low=0", "c-blue", "t-blue"),
        (1, 150, 230, "1", "lbl=1, low=0", "c-teal", "t-teal"),
        (2, 85, 315, "2", "lbl=2, low=0", "c-teal", "t-teal"),
        (3, 235, 315, "3", "lbl=3, low=3", "c-red", "t-red"),
    ]

    # Tree edges
    b.append(arrow(150, 173, 150, 202, "wire"))
    b.append(arrow(136, 255, 98, 290, "wire"))
    b.append(arrow(166, 255, 220, 290, "red"))
    b.append('  <text class="monob t-red" x="218" y="268">BRIDGE</text>')

    # Back edge 2 -> 0 (curved dashed purple)
    b.append('  <path d="M62,310 C22,260 22,185 118,148" class="w-purple" stroke-width="2" stroke-dasharray="6 4"/>')
    b.append('  <polygon points="122,147 112,145 115,150 113,155" class="a-purple"/>')
    b.append('  <text class="small t-purple" x="28" y="232">back edge</text>')
    b.append('  <text class="mono t-purple" x="28" y="248">2 -&gt; 0</text>')

    for _, cx, cy, nid, sub, cls, tone in nodes:
        b.append(f'  <rect class="{cls}" x="{cx-48}" y="{cy-24}" width="96" height="48" rx="10"/>')
        b.append(f'  <text class="monob {tone}" x="{cx}" y="{cy-4}" text-anchor="middle">node {nid}</text>')
        b.append(f'  <text class="small" x="{cx}" y="{cy+15}" text-anchor="middle">{sub}</text>')

    # Right panel: Step-by-step evaluation table
    rx = 328
    b.append(f'  <text class="monob t-blue" x="{rx}" y="122">Post-Order Low-Link Evaluation</text>')
    steps = [
        ("1. Visit 0 -> 1 -> 2", "label = [0,1,2,-], low = [0,1,2,-]", "c-gray"),
        ("2. Back edge 2 -> 0", "low[2] = min(2, label[0]) = 0", "c-purple"),
        ("3. Return 2 -> 1", "low[2]=0 <= label[1]=1 (not bridge); low[1]=0", "c-teal"),
        ("4. Visit 1 -> 3", "label[3]=3, low[3]=3 (no back edges)", "c-gray"),
        ("5. Return 3 -> 1", "low[3]=3 > label[1]=1 -> BRIDGE [1, 3]", "c-red"),
    ]
    for idx, (st, desc, cls) in enumerate(steps):
        sy = 136 + idx * 44
        b.append(f'  <rect class="{cls}" x="{rx}" y="{sy}" width="444" height="36" rx="7" opacity="0.6"/>')
        b.append(f'  <text class="monob" x="{rx + 10}" y="{sy + 15}">{escape(st)}</text>')
        b.append(f'  <text class="small" x="{rx + 10}" y="{sy + 31}">{escape(desc)}</text>')

    # Bottom invariant strip
    b.append('  <rect class="c-amber" x="28" y="368" width="744" height="52" rx="10"/>')
    b.append('  <text class="monob t-amber" x="44" y="390">Bridge Condition: Tree Edge (u, v) is a Bridge iff low[v] &gt; label[u]</text>')
    b.append('  <text class="small" x="44" y="409">If subtree(v) reaches u or an ancestor via any back edge, low[v] &lt;= label[u] and a cycle protects (u, v).</text>')

    write_pair(
        "ch17_critical_connections_in_a_network_trace",
        H,
        "Critical Connections (Tarjan Bridges): Discovery Time vs Low-Link Trace",
        "Back edge 2->0 lowers low[2] and low[1] to 0, isolating (1, 3) as the sole bridge",
        b,
    )


def gen_reconstruct_itinerary_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="90">Dead-End Trap: tickets = [["JFK","KUL"], ["JFK","NRT"], ["NRT","JFK"]]</text>')

    # Left panel: Why greedy pre-order fails
    b.append('  <rect class="c-red" x="28" y="108" width="356" height="122" rx="10"/>')
    b.append('  <text class="monob t-red" x="44" y="132">1. Greedy Pre-Order Fails</text>')
    b.append('  <text class="small" x="44" y="154">At JFK, min-heap offers "KUL" &lt; "NRT".</text>')
    b.append('  <text class="small" x="44" y="174">Pre-order emits ["JFK", "KUL"] and stalls:</text>')
    b.append('  <text class="small" x="44" y="194">KUL has out-degree 0, leaving ["JFK","NRT"]</text>')
    b.append('  <text class="small" x="44" y="214">and ["NRT","JFK"] permanently unused.</text>')

    # Right panel: Hierholzer post-order resolution
    b.append('  <rect class="c-green" x="404" y="108" width="368" height="122" rx="10"/>')
    b.append('  <text class="monob t-green" x="420" y="132">2. Hierholzer Post-Order Splices Cycles</text>')
    b.append('  <text class="small" x="420" y="154">Dead-end KUL finishes first -> addFirst("KUL").</text>')
    b.append('  <text class="small" x="420" y="174">DFS returns to JFK, which still has "NRT" in heap.</text>')
    b.append('  <text class="small" x="420" y="194">Traverses JFK -> NRT -> JFK, then prepends in</text>')
    b.append('  <text class="small" x="420" y="214">reverse unwind order before "KUL".</text>')

    # Bottom trace table
    cols = [("Step", 28), ("DFS Call / Action", 118), ("JFK Heap", 368), ("itinerary (front-prepended)", 510)]
    b.append('  <rect class="c-gray" x="28" y="246" width="744" height="26" rx="6"/>')
    for text, x in cols:
        b.append(f'  <text class="monob muted" x="{x + 6}" y="264">{text}</text>')

    rows = [
        ("1", "dfs(JFK) polls KUL -> dfs(KUL)", "[NRT]", "[]"),
        ("2", "KUL empty -> addFirst(KUL)", "[NRT]", "[KUL]"),
        ("3", "Back at JFK: poll NRT -> dfs(NRT)", "[]", "[KUL]"),
        ("4", "dfs(NRT) polls JFK -> dfs(JFK)", "[]", "[KUL]"),
        ("5", "Unwind JFK, NRT, JFK -> addFirst", "[]", "[JFK, NRT, JFK, KUL]"),
    ]
    for idx, (st, act, hp, itin) in enumerate(rows):
        ry = 278 + idx * 29
        cls = "c-green" if idx == 4 else ("c-amber" if idx == 1 else "c-gray")
        op = "0.65" if idx in (1, 4) else "0.35"
        b.append(f'  <rect class="{cls}" x="28" y="{ry}" width="744" height="25" rx="5" opacity="{op}"/>')
        b.append(f'  <text class="monob" x="34" y="{ry + 17}">{st}</text>')
        b.append(f'  <text class="small" x="124" y="{ry + 17}">{escape(act)}</text>')
        b.append(f'  <text class="mono t-blue" x="374" y="{ry + 17}">{escape(hp)}</text>')
        b.append(f'  <text class="monob t-green" x="516" y="{ry + 17}">{escape(itin)}</text>')

    write_pair(
        "ch17_reconstruct_itinerary_trace",
        H,
        "Reconstruct Itinerary (Hierholzer): Post-Order Dead-End Deferral",
        "Prepending airports upon exhausting outgoing edges splices side cycles ahead of the terminal suffix",
        b,
    )


def main():
    gen_max_flow_trace()
    gen_tsp_held_karp_trace()
    gen_bellman_ford_trace()
    gen_critical_connections_trace()
    gen_reconstruct_itinerary_trace()
    print("Generated 5 Chapter 17 secondary Light+Dark SVG pairs.")


if __name__ == "__main__":
    main()
