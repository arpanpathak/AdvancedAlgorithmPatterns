#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 07
(Heaps & Priority Queues) using tools/figkit.py.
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


def gen_find_median_trace():
    H = 420
    b = []
    stages = [
        ("Step 1: addNum(1)", "[]", "[1]", "min -> max -> min", "1.0", "blue"),
        ("Step 2: addNum(2)", "[1]", "[2]", "stage 2, move 1 -> max", "1.5", "teal"),
        ("Step 3: addNum(3)", "[1]", "[2, 3]", "move 2, rebalance 2 -> min", "2.0", "purple"),
        ("Step 4: addNum(0)", "[1, 0]", "[2, 3]", "stage 0, move 0 -> max", "1.5", "green"),
    ]
    col_w = 174
    gap = 16
    start_x = 28
    top_y = 84

    for idx, (label, lo, hi, op, med, tone) in enumerate(stages):
        x = start_x + idx * (col_w + gap)
        b.append(f'  <rect class="c-{tone}" x="{x}" y="{top_y}" width="{col_w}" height="214" rx="10"/>')
        b.append(f'  <text class="monob t-{tone}" x="{x + col_w/2:.1f}" y="{top_y + 24}" text-anchor="middle">{escape(label)}</text>')
        b.append(f'  <line class="hair" x1="{x + 12}" y1="{top_y + 34}" x2="{x + col_w - 12}" y2="{top_y + 34}"/>')

        # Lower max-heap box
        b.append(f'  <rect class="card" x="{x + 12}" y="{top_y + 44}" width="{col_w - 24}" height="46" rx="7"/>')
        b.append(f'  <text class="small muted" x="{x + col_w/2:.1f}" y="{top_y + 60}" text-anchor="middle">lower (maxHeap)</text>')
        b.append(f'  <text class="monob" x="{x + col_w/2:.1f}" y="{top_y + 80}" text-anchor="middle">{escape(lo)}</text>')

        # Upper min-heap box
        b.append(f'  <rect class="card" x="{x + 12}" y="{top_y + 100}" width="{col_w - 24}" height="46" rx="7"/>')
        b.append(f'  <text class="small muted" x="{x + col_w/2:.1f}" y="{top_y + 116}" text-anchor="middle">upper (minHeap)</text>')
        b.append(f'  <text class="monob" x="{x + col_w/2:.1f}" y="{top_y + 136}" text-anchor="middle">{escape(hi)}</text>')

        # Transfer note + median pill
        b.append(f'  <text class="small muted" x="{x + col_w/2:.1f}" y="{top_y + 166}" text-anchor="middle">{escape(op)}</text>')
        b.append(f'  <rect class="m-{tone}" x="{x + 28}" y="{top_y + 176}" width="{col_w - 56}" height="26" rx="6"/>')
        b.append(f'  <text class="monob t-{tone}" x="{x + col_w/2:.1f}" y="{top_y + 193}" text-anchor="middle">median = {escape(med)}</text>')

        if idx < len(stages) - 1:
            b.append(arrow(x + col_w + 2, top_y + 106, x + col_w + gap - 2, top_y + 106, tone=tone))

    # Bottom invariant card
    b.append('  <rect class="c-gray" x="28" y="314" width="744" height="86" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="338">Partition &amp; Size Invariants (O(log n) addNum, O(1) findMedian)</text>')
    b.append('  <text class="mono muted" x="46" y="362">1. Order invariant: every element in lower (maxHeap) &lt;= every element in upper (minHeap).</text>')
    b.append('  <text class="mono muted" x="46" y="384">2. Size invariant: |upper| - |lower| in {0, 1}. Odd count -&gt; upper.peek(); even -&gt; mean of roots.</text>')

    write_pair(
        "ch07_find_median_from_data_stream_trace",
        H,
        "Find Median From Data Stream: Two-Heap Staging and Rebalance Trace",
        "Routing each arrival through upper minHeap to lower maxHeap preserves global order without case splits",
        b,
    )


def gen_sliding_window_median_trace():
    H = 420
    b = []
    rows = [
        ("w0 [1, 3, -1]", "max:[1, -1] | min:[3]", "dead: {}", "root 1 live -> med = 1.0", "blue"),
        ("w1 [3, -1, -3]", "max:[-1, -3] | min:[3, 1*]", "dead: {1:1}", "1* buried in min; med = -1.0", "teal"),
        ("w2 [-1, -3, 5]", "max:[-1, -3] | min:[5, 3*, 1*]", "dead: {1:1, 3:1}", "prune 1*, 3* at min root -> med = -1.0", "amber"),
        ("w3 [-3, 5, 3]", "max:[3, -3] | min:[5]", "dead: {}", "evict -1; prune; med = 3.0", "green"),
    ]
    y = 84
    row_h = 48
    gap = 10
    for lbl, heaps, dead, action, tone in rows:
        b.append(f'  <rect class="c-{tone}" x="28" y="{y}" width="744" height="{row_h}" rx="9"/>')
        b.append(f'  <rect class="m-{tone}" x="38" y="{y + 8}" width="136" height="32" rx="6"/>')
        b.append(f'  <text class="monob t-{tone}" x="106" y="{y + 29}" text-anchor="middle">{escape(lbl)}</text>')
        b.append(f'  <text class="mono" x="188" y="{y + 29}">{escape(heaps)}</text>')
        b.append(f'  <text class="mono t-{tone}" x="424" y="{y + 29}">{escape(dead)}</text>')
        b.append(f'  <text class="small muted" x="556" y="{y + 29}">{escape(action)}</text>')
        y += row_h + gap

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="320" width="744" height="82" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="344">Lazy Deletion Invariant (Starred Entries Are Logically Expired)</text>')
    b.append('  <text class="mono muted" x="46" y="366">1. Departing elements increment dead[x] in O(1) without scanning interior heap nodes.</text>')
    b.append('  <text class="mono muted" x="46" y="388">2. Balance tracks logical sizes; prune() pops dead roots only when they surface at peek().</text>')

    write_pair(
        "ch07_sliding_window_median_trace",
        H,
        "Sliding Window Median: Dual-Heap Lazy Deletion Trace (k = 3)",
        "Tracing nums = [1, 3, -1, -3, 5, 3] across four windows with deferred root pruning",
        b,
    )


def gen_trapping_rain_water_ii_trace():
    H = 420
    b = []
    # Left panel: 3x6 elevation grid
    grid = [
        [1, 4, 3, 1, 3, 2],
        [3, 2, 1, 3, 2, 4],
        [2, 3, 3, 2, 3, 1],
    ]
    trapped = {(1, 1): 1, (1, 2): 2, (1, 4): 1}  # illustrative trapped units on classic 3x6 grid: (1,1)=1, (1,2)=2, (1,4)=1 -> total 4
    b.append('  <text class="head" x="28" y="92">Elevation Grid &amp; Trapped Cells</text>')
    gx, gy = 28, 106
    cw, ch = 54, 52
    for r in range(3):
        for c in range(6):
            x = gx + c * (cw + 4)
            y = gy + r * (ch + 4)
            is_border = r == 0 or r == 2 or c == 0 or c == 5
            if is_border:
                cls = "c-gray"
                sub = "wall"
                tcls = "muted"
            elif (r, c) in trapped:
                cls = "c-blue"
                sub = f"+{trapped[(r, c)]}w"
                tcls = "t-blue"
            else:
                cls = "c-amber"
                sub = "ridge"
                tcls = "t-amber"
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{cw}" height="{ch}" rx="7"/>')
            b.append(f'  <text class="monob" x="{x + cw/2:.1f}" y="{y + 24}" text-anchor="middle">{grid[r][c]}</text>')
            b.append(f'  <text class="small {tcls}" x="{x + cw/2:.1f}" y="{y + 42}" text-anchor="middle">{sub}</text>')

    # Right panel: Min-heap frontier progression
    b.append('  <text class="head" x="404" y="92">Contracting Boundary Min-Heap</text>')
    steps = [
        ("Seed perimeter", "14 border cells pushed; min wall h = 1", "gray"),
        ("Pop h = 2 at (0,5),(2,0),(2,3)", "Neighbors (1,1)=2, (1,4)=2 -> +0 or ridge", "teal"),
        ("Pop h = 3 at (1,0),(0,2),(2,1)", "Discover (1,1): h=3 > 2 -> +1 water, push 3", "blue"),
        ("Expand h = 3 into (1,2),(1,4)", "(1,2): 3-1 = +2 water; (1,4): 3-2 = +1 water", "green"),
    ]
    sy = 106
    for title, desc, tone in steps:
        b.append(f'  <rect class="c-{tone}" x="404" y="{sy}" width="368" height="44" rx="8"/>')
        b.append(f'  <text class="monob t-{tone}" x="418" y="{sy + 18}">{escape(title)}</text>')
        b.append(f'  <text class="small muted" x="418" y="{sy + 35}">{escape(desc)}</text>')
        sy += 50

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="316" width="744" height="84" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="340">Weakest-Wall Contraction Invariant (Total Water = 1 + 2 + 1 = 4)</text>')
    b.append('  <text class="mono muted" x="46" y="362">1. Popping minimum boundary cell h guarantees no escape path exists below elevation h.</text>')
    b.append('  <text class="mono muted" x="46" y="384">2. Unvisited neighbor (nr,nc) traps max(0, h - height) and joins frontier at max(h, height).</text>')

    write_pair(
        "ch07_trapping_rain_water_ii_trace",
        H,
        "Trapping Rain Water II: Min-Heap Perimeter Contraction Trace",
        "Expanding inward from the lowest boundary wall finalizes each interior cell's minimax water level",
        b,
    )


def gen_skyline_trace():
    H = 420
    b = []
    # Top timeline of sorted sweep events
    events = [
        ("(2, -10)", "start h=10", "{10, 0}", "emit [2,10]", "blue"),
        ("(3, -15)", "start h=15", "{15, 10, 0}", "emit [3,15]", "purple"),
        ("(5, -12)", "start h=12", "{15, 12, 10, 0}", "no change", "gray"),
        ("(7, +15)", "end h=15", "{12, 10, 0}", "emit [7,12]", "teal"),
        ("(9, +10)", "end h=10", "{12, 0}", "no change", "gray"),
        ("(12, +12)", "end h=12", "{0}", "emit [12,0]", "green"),
    ]
    cw = 114
    gap = 12
    sx = 28
    ty = 90
    for idx, (ev, kind, mset, out, tone) in enumerate(events):
        x = sx + idx * (cw + gap)
        b.append(f'  <rect class="c-{tone}" x="{x}" y="{ty}" width="{cw}" height="196" rx="9"/>')
        b.append(f'  <rect class="m-{tone}" x="{x + 8}" y="{ty + 10}" width="{cw - 16}" height="28" rx="6"/>')
        b.append(f'  <text class="monob t-{tone}" x="{x + cw/2:.1f}" y="{ty + 29}" text-anchor="middle">{escape(ev)}</text>')
        b.append(f'  <text class="small muted" x="{x + cw/2:.1f}" y="{ty + 56}" text-anchor="middle">{escape(kind)}</text>')
        b.append(f'  <text class="small muted" x="{x + cw/2:.1f}" y="{ty + 84}" text-anchor="middle">active heights</text>')
        b.append(f'  <rect class="card" x="{x + 6}" y="{ty + 92}" width="{cw - 12}" height="38" rx="6"/>')
        b.append(f'  <text class="small" x="{x + cw/2:.1f}" y="{ty + 115}" text-anchor="middle">{escape(mset)}</text>')
        b.append(f'  <text class="small muted" x="{x + cw/2:.1f}" y="{ty + 150}" text-anchor="middle">output</text>')
        b.append(f'  <text class="monob t-{tone}" x="{x + cw/2:.1f}" y="{ty + 172}" text-anchor="middle">{escape(out)}</text>')
        if idx < len(events) - 1:
            b.append(arrow(x + cw + 1, ty + 110, x + cw + gap - 1, ty + 110, tone="wire"))

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="308" width="744" height="92" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="332">Event-Encoding &amp; Max-Multiset Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="356">1. Sorting (x, -h) for starts and (x, +h) for ends resolves all same-x tie breaks automatically.</text>')
    b.append('  <text class="mono muted" x="46" y="378">2. Ground level {0: 1} stays permanently active; emit [x, max] iff max != previousHeight.</text>')

    write_pair(
        "ch07_the_skyline_problem_trace",
        H,
        "The Skyline Problem: Sweep-Line Event and Active Multiset Trace",
        "Cluster [[2,9,10], [3,7,15], [5,12,12]] processed in sorted critical-event order",
        b,
    )


def gen_merge_k_sorted_lists_trace():
    H = 420
    b = []
    # Top: three input lists
    b.append('  <text class="head" x="28" y="92">Input Sorted Lists (k = 3)</text>')
    lists = [
        ("L0", ["1", "4", "5"], "blue", 106),
        ("L1", ["1", "3", "4"], "teal", 156),
        ("L2", ["2", "6"], "purple", 206),
    ]
    for name, vals, tone, y in lists:
        b.append(f'  <text class="monob t-{tone}" x="28" y="{y + 24}">{name}:</text>')
        cx = 64
        for i, v in enumerate(vals):
            b.append(f'  <rect class="c-{tone}" x="{cx}" y="{y}" width="44" height="34" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + 22}" y="{y + 22}" text-anchor="middle">{v}</text>')
            if i < len(vals) - 1:
                b.append(arrow(cx + 44, y + 17, cx + 62, y + 17, tone=tone))
            cx += 62

    # Right: Min-Heap extraction trace
    b.append('  <text class="head" x="280" y="92">Size-&lt;=k Min-Heap Frontier Transitions</text>')
    steps = [
        ("Init", "heap = [1(L0), 1(L1), 2(L2)]", "out: []", "gray"),
        ("Pop 1(L0)", "push 4(L0) -> [1(L1), 2(L2), 4(L0)]", "out: [1]", "blue"),
        ("Pop 1(L1)", "push 3(L1) -> [2(L2), 3(L1), 4(L0)]", "out: [1, 1]", "teal"),
        ("Pop 2(L2)", "push 6(L2) -> [3(L1), 4(L0), 6(L2)]", "out: [1, 1, 2]", "purple"),
        ("Drain...", "pop 3, 4, 4, 5, 6 in O(log k) each", "out: [1,1,2,3,4,4,5,6]", "green"),
    ]
    sy = 104
    for lbl, heap_s, out_s, tone in steps:
        b.append(f'  <rect class="c-{tone}" x="280" y="{sy}" width="492" height="34" rx="7"/>')
        b.append(f'  <text class="monob t-{tone}" x="292" y="{sy + 21}">{escape(lbl)}</text>')
        b.append(f'  <text class="small" x="378" y="{sy + 21}">{escape(heap_s)}</text>')
        b.append(f'  <text class="small muted" x="626" y="{sy + 21}">{escape(out_s)}</text>')
        sy += 40

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="316" width="744" height="84" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="340">K-Way Frontier Invariant (O(N log k) Time, O(k) Auxiliary Space)</text>')
    b.append('  <text class="mono muted" x="46" y="362">1. At most one node per input list resides in the min-heap, bounding heap height to log2(k).</text>')
    b.append('  <text class="mono muted" x="46" y="384">2. Extracting the root and pushing root.next preserves global sorted order across all k lists.</text>')

    write_pair(
        "ch07_merge_k_sorted_lists_trace",
        H,
        "Merge K Sorted Lists: K-Way Min-Heap Frontier Trace",
        "Refilling the heap with each popped node's successor maintains an active frontier of size at most k",
        b,
    )


if __name__ == "__main__":
    gen_find_median_trace()
    gen_sliding_window_median_trace()
    gen_trapping_rain_water_ii_trace()
    gen_skyline_trace()
    gen_merge_k_sorted_lists_trace()
    print("Generated 5 Chapter 07 secondary Light + Dark SVG pairs.")
