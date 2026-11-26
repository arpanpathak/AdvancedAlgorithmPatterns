#!/usr/bin/env python3
"""Bespoke, textbook-grade Light + Dark Material Design SVG diagrams for
flagship algorithms across Chapters 3 through 18.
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
    (OUT_L / f"{name}.svg").write_text(wrap_svg(figkit.LIGHT, H, title, subtitle, body), encoding="utf-8")
    (OUT_D / f"{name}.svg").write_text(wrap_svg(figkit.DARK, H, title, subtitle, body), encoding="utf-8")


def gen_trapping_rain_water():
    H = 380
    b = []
    bars = [0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1]
    water = [0, 0, 1, 0, 1, 2, 1, 0, 0, 1, 0, 0]
    b.append('  <text class="monob t-blue" x="28" y="90">Elevation Profile &amp; Trapped Water: water[i] = max(0, min(leftMax, rightMax) - height[i])</text>')
    unit = 44
    base_y = 264
    for i, (h, w) in enumerate(zip(bars, water)):
        x = 46 + i * 59
        if w > 0:
            wy = base_y - (h + w) * unit
            b.append(f'  <rect class="c-teal" x="{x}" y="{wy}" width="46" height="{w * unit}" rx="4"/>')
            b.append(f'  <text class="monob t-teal" x="{x+23}" y="{wy + w*unit/2 + 5:.0f}" text-anchor="middle">+{w}</text>')
        if h > 0:
            hy = base_y - h * unit
            b.append(f'  <rect class="c-blue" x="{x}" y="{hy}" width="46" height="{h * unit}" rx="4"/>')
            b.append(f'  <text class="monob" x="{x+23}" y="{hy + 20}" text-anchor="middle">{h}</text>')
        b.append(f'  <text class="small muted" x="{x+23}" y="{base_y + 18}" text-anchor="middle">[{i}]</text>')
    b.append(f'  <line class="hair" x1="36" y1="{base_y}" x2="764" y2="{base_y}"/>')
    b.append('  <rect class="c-purple" x="28" y="298" width="744" height="62" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="322">Two-Pointer Invariant: advance whichever side has smaller max wall (bottleneck is guaranteed)</text>')
    b.append('  <text class="mono muted" x="46" y="344">Total trapped water = 1 + 1 + 2 + 1 + 1 = 6 units  |  Time: O(n)  |  Space: O(1)</text>')
    write_pair("ch03_trapping_rain_water", H, "Trapping Rain Water: Two-Pointer Bottleneck Geometry",
               "height = [0,1,0,2,1,0,1,3,2,1,2,1]  |  Shaded teal cells show trapped water volume = 6", b)


def gen_sliding_window_max():
    H = 420
    b = []
    nums = [1, 3, -1, -3, 5, 3, 6, 7]
    b.append('  <text class="monob t-blue" x="28" y="90">Monotonic Decreasing Deque Invariant (k = 3): front always holds current window maximum</text>')
    for i, v in enumerate(nums):
        x = 48 + i * 88
        cls = "c-teal" if 2 <= i <= 4 else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x}" y="106" width="72" height="42" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+36}" y="132" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x+36}" y="162" text-anchor="middle">i={i}</text>')
    steps = [
        ("i=0..2 [1, 3, -1]", "dq = [1(3), 2(-1)]", "pop 0(1)<=3 -> emit nums[1] = 3"),
        ("i=3    [3, -1, -3]", "dq = [1(3), 2(-1), 3(-3)]", "decreasing -> emit nums[1] = 3"),
        ("i=4    [-1, -3, 5]", "dq = [4(5)]", "expire 1; pop -3,-1 <= 5 -> emit 5"),
        ("i=5    [-3, 5, 3]", "dq = [4(5), 5(3)]", "push 5(3) -> emit nums[4] = 5"),
        ("i=6..7 [5, 3, 6] -> [3, 6, 7]", "dq = [6(6)] -> [7(7)]", "pop smaller tails -> emit 6, 7"),
    ]
    y = 184
    for idx, (win, dq, act) in enumerate(steps):
        cls = "c-teal" if idx == 4 else "c-purple"
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="32" rx="6"/>')
        b.append(f'  <text class="monob" x="40" y="{y+21}">{escape(win)}</text>')
        b.append(f'  <text class="mono t-teal" x="276" y="{y+21}">{escape(dq)}</text>')
        b.append(f'  <text class="mono muted" x="506" y="{y+21}">{escape(act)}</text>')
        y += 38
    b.append('  <text class="mono muted" x="28" y="398">Amortized O(n): every index enters and leaves the deque at most once. Output = [3, 3, 5, 5, 6, 7].</text>')
    write_pair("ch15_sliding_window_maximum", H, "Sliding Window Maximum: Monotonic Deque Evolution",
               "nums = [1, 3, -1, -3, 5, 3, 6, 7], k = 3  |  O(n) time, O(k) deque space", b)


def gen_largest_rect():
    H = 400
    b = []
    hs = [2, 1, 5, 6, 2, 3]
    b.append('  <text class="monob t-blue" x="28" y="90">Histogram Bars &amp; Monotonic Increasing Stack (heights = [2, 1, 5, 6, 2, 3])</text>')
    base = 266
    for i, h in enumerate(hs):
        x = 64 + i * 74
        bh = h * 24
        cls = "m-teal" if i in (2, 3) else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x}" y="{base-bh}" width="54" height="{bh}" rx="6"/>')
        b.append(f'  <text class="monob" x="{x+27}" y="{base-bh-6}" text-anchor="middle">{h}</text>')
        b.append(f'  <text class="small muted" x="{x+27}" y="{base+18}" text-anchor="middle">[{i}]</text>')
    # Highlight optimal 5x2 = 10 rectangle across indices 2 and 3
    b.append(f'  <rect class="o-teal" x="210" y="{base-5*24}" width="132" height="{5*24}" rx="6" stroke-dasharray="5 3"/>')
    b.append('  <rect class="c-purple" x="526" y="106" width="246" height="162" rx="10"/>')
    b.append('  <text class="monob t-purple" x="544" y="132">Pop Events (When h &lt; top)</text>')
    b.append('  <text class="mono" x="544" y="158">i=1 (h=1): pop 2 -&gt; 2*1 = 2</text>')
    b.append('  <text class="mono" x="544" y="182">i=4 (h=2): pop 6 -&gt; 6*1 = 6</text>')
    b.append('  <text class="monob t-teal" x="544" y="206">i=4 (h=2): pop 5 -&gt; 5*2 = 10</text>')
    b.append('  <text class="mono" x="544" y="230">flush: pop 3,2,1 -&gt; max=10</text>')
    b.append('  <rect class="c-teal" x="28" y="302" width="744" height="72" rx="9"/>')
    b.append('  <text class="monob t-teal" x="46" y="328">Invariant: When bar j pops stack top t, left boundary is new stack top and right boundary is j.</text>')
    b.append('  <text class="mono" x="46" y="352">Width = j - stack.top() - 1  |  Max Area = 5 × 2 = 10  |  Time: O(n) amortized, Space: O(n)</text>')
    write_pair("ch08_largest_rectangle_in_histogram", H, "Largest Rectangle in Histogram: Monotonic Stack Spans",
               "heights = [2, 1, 5, 6, 2, 3]  |  Each bar popped exactly once when first shorter right bar arrives", b)


def gen_dual_heap_median():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Dual-Heap Partition Invariant: max(Lower Half) &lt;= min(Upper Half), |Lower| - |Upper| in {0, 1}</text>')
    b.append('  <rect class="c-blue" x="44" y="114" width="320" height="164" rx="12"/>')
    b.append('  <text class="monob t-blue" x="204" y="142" text-anchor="middle">Max-Heap (Lower Half)</text>')
    b.append('  <circle class="m-blue" cx="204" cy="182" r="22"/><text class="monob" x="204" y="187" text-anchor="middle">5</text>')
    b.append('  <circle class="card" cx="144" cy="240" r="19"/><text class="monob" x="144" y="245" text-anchor="middle">2</text>')
    b.append('  <circle class="card" cx="264" cy="240" r="19"/><text class="monob" x="264" y="245" text-anchor="middle">3</text>')
    b.append('  <line class="w-blue" x1="188" y1="198" x2="156" y2="224" stroke-width="2"/>')
    b.append('  <line class="w-blue" x1="220" y1="198" x2="252" y2="224" stroke-width="2"/>')

    b.append('  <rect class="c-teal" x="436" y="114" width="320" height="164" rx="12"/>')
    b.append('  <text class="monob t-teal" x="596" y="142" text-anchor="middle">Min-Heap (Upper Half)</text>')
    b.append('  <circle class="m-teal" cx="596" cy="182" r="22"/><text class="monob" x="596" y="187" text-anchor="middle">8</text>')
    b.append('  <circle class="card" cx="536" cy="240" r="19"/><text class="monob" x="536" y="245" text-anchor="middle">10</text>')
    b.append('  <circle class="card" cx="656" cy="240" r="19"/><text class="monob" x="656" y="245" text-anchor="middle">14</text>')
    b.append('  <line class="w-teal" x1="580" y1="198" x2="548" y2="224" stroke-width="2"/>')
    b.append('  <line class="w-teal" x1="612" y1="198" x2="644" y2="224" stroke-width="2"/>')

    b.append('  <line class="w-purple" x1="364" y1="182" x2="436" y2="182" stroke-width="2.4" stroke-dasharray="4 3"/>')
    b.append('  <text class="monob t-purple" x="400" y="172" text-anchor="middle">5 &lt;= 8</text>')
    b.append('  <rect class="c-purple" x="28" y="298" width="744" height="62" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="322">O(1) Median Query: even size -&gt; (5 + 8) / 2.0 = 6.5  |  odd size -&gt; lower.peek()</text>')
    b.append('  <text class="mono muted" x="46" y="344">addNum(x): push to lower, move lower.pop() to upper, rebalance if upper.len() &gt; lower.len() (O(log n)).</text>')
    write_pair("ch07_find_median_from_data_stream", H, "Find Median from Data Stream: Balanced Dual-Heap Partition",
               "Stream [2, 3, 5, 8, 10, 14]  |  O(log n) insertion, O(1) median query", b)


def gen_dijkstra():
    H = 400
    b = []
    pts = [(94, 194, "0 (d=0)"), (260, 120, "1 (d=2)"), (260, 268, "2 (d=3)"), (450, 120, "3 (d=5)"), (450, 268, "4 (d=7)"), (640, 194, "5 (d=9)")]
    edges = [(0, 1, "2", True), (0, 2, "5", False), (1, 2, "1", True), (1, 3, "3", True), (2, 4, "4", True), (3, 5, "4", True), (4, 5, "6", False)]
    b.append('  <text class="monob t-blue" x="28" y="90">Greedy Shortest-Path Relaxation (Non-Negative Weights): Extract Min-Distance Vertex from Priority Queue</text>')
    for u, v, w, hi in edges:
        x1, y1, _ = pts[u]
        x2, y2, _ = pts[v]
        b.append(f'  <line class="{"w-teal" if hi else "w-wire"}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{"2.8" if hi else "1.6"}"/>')
        b.append(f'  <text class="monob {"t-teal" if hi else "muted"}" x="{(x1+x2)//2}" y="{(y1+y2)//2 - 8}" text-anchor="middle">{w}</text>')
    for i, (x, y, lbl) in enumerate(pts):
        cls = "m-teal" if i in (0, 1, 3, 5) else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x-42}" y="{y-20}" width="84" height="40" rx="20"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y+5}" text-anchor="middle">{lbl}</text>')
    b.append('  <rect class="c-purple" x="28" y="316" width="744" height="64" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="340">Relaxation Rule: if dist[u] + w(u, v) &lt; dist[v], update dist[v] and push (dist[v], v) to min-heap</text>')
    b.append('  <text class="mono muted" x="46" y="362">Stale heap entries skipped via if d &gt; dist[u] { continue; }  |  Time: O((V + E) log V), Space: O(V + E)</text>')
    write_pair("ch17_network_delay_time", H, "Dijkstra Shortest Path: Priority-Queue Edge Relaxation",
               "Teal edges form the shortest-path tree rooted at vertex 0 (all edge weights >= 0)", b)


def main():
    gen_trapping_rain_water()
    gen_sliding_window_max()
    gen_largest_rect()
    gen_dual_heap_median()
    gen_dijkstra()
    print("Generated 5 bespoke textbook-grade Light + Dark SVGs across Ch 03, 07, 08, 15, 17.")


if __name__ == "__main__":
    main()
