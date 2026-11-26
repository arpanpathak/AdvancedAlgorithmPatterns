#!/usr/bin/env python3
"""Generate secondary Light + Dark Material Design SVG diagrams for Chapter 2
(Dynamic Programming) illustrating second visual concepts: DAG vs recursion tree,
patience-sorting tails evolution, 0/1 vs unbounded knapsack scan direction,
edit-distance alignment matrix, interval DP diagonal fill, and maximal-square
bottleneck geometry.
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


def gen_pattern_primer_dag():
    H = 380
    b = []
    # Left panel: Exponential Recursion Tree
    b.append('  <text class="monob t-red" x="28" y="92">1. Exhaustive Tree: Overlapping Subproblems Recomputed</text>')
    nodes = [
        (195, 124, "F(4)", "c-blue"),
        (115, 178, "F(3)", "c-amber"), (275, 178, "F(2)", "c-red"),
        (72, 232, "F(2)", "c-red"), (158, 232, "F(1)", "c-gray"),
        (238, 232, "F(1)", "c-gray"), (312, 232, "F(0)", "c-gray"),
    ]
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    for u, v in edges:
        x1, y1, _, _ = nodes[u]
        x2, y2, _, _ = nodes[v]
        b.append(f'  <line class="hair" x1="{x1}" y1="{y1+16}" x2="{x2}" y2="{y2-16}" stroke-width="1.6"/>')
    for x, y, lbl, cls in nodes:
        b.append(f'  <rect class="{cls}" x="{x-26}" y="{y-16}" width="52" height="32" rx="7"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y+5}" text-anchor="middle">{lbl}</text>')
    b.append('  <text class="small t-red" x="195" y="274" text-anchor="middle">Red nodes: F(2) evaluated repeatedly -&gt; O(phi^n) leaves</text>')

    # Divider
    b.append('  <line class="hair" x1="398" y1="80" x2="398" y2="288"/>')

    # Right panel: Topological DAG & Rolling Buffer
    b.append('  <text class="monob t-teal" x="422" y="92">2. Topological DAG + O(1) Rolling Window</text>')
    dag_x = [455, 525, 595, 665, 735]
    for i, x in enumerate(dag_x):
        cls = "m-teal" if i >= 3 else "c-teal"
        b.append(f'  <rect class="{cls}" x="{x-24}" y="128" width="48" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{x}" y="151" text-anchor="middle">dp[{i}]</text>')
        if i + 1 < len(dag_x):
            b.append(f'  <line class="w-teal" x1="{x+24}" y1="146" x2="{dag_x[i+1]-24}" y2="146" stroke-width="1.8"/>')
        if i + 2 < len(dag_x):
            mx = (x + dag_x[i+2]) // 2
            b.append(f'  <path class="w-blue" d="M {x} 128 Q {mx} 102 {dag_x[i+2]} 128" stroke-width="1.5"/>')

    b.append('  <rect class="c-blue" x="422" y="196" width="350" height="72" rx="9"/>')
    b.append('  <text class="monob t-blue" x="438" y="220">Rolling State Compression (Window Size = 2)</text>')
    b.append('  <text class="mono muted" x="438" y="242">prev2 = dp[i-2],  prev1 = dp[i-1]</text>')
    b.append('  <text class="mono muted" x="438" y="260">curr  = prev1 + prev2   =&gt;  O(n) time, O(1) space</text>')

    # Footer
    b.append('  <rect class="c-gray" x="28" y="302" width="744" height="56" rx="9"/>')
    b.append('  <text class="monob" x="46" y="326">Design Invariant: State Space S x Transitions T = O(S * T)</text>')
    b.append('  <text class="mono muted" x="46" y="346">Top-down memoizes on demand; bottom-up sweeps topological order to unlock rolling arrays.</text>')
    write_pair("ch02_pattern_primer_dag", H, "Subproblem Collapse: Recursion Tree to Topological DAG",
               "Deduplicating overlapping states collapses exponential trees into linear or polynomial passes", b)


def gen_lis_patience_tails():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Patience-Sorting Tails Array Evolution on nums = [10, 9, 2, 5, 3, 7, 101, 18]</text>')
    rows = [
        ("num = 10", ["10"], "append (len 1)", 0),
        ("num = 9",  ["9"], "replace tails[0]", 0),
        ("num = 2",  ["2"], "replace tails[0]", 0),
        ("num = 5",  ["2", "5"], "append (len 2)", 1),
        ("num = 3",  ["2", "3"], "replace tails[1]", 1),
        ("num = 7",  ["2", "3", "7"], "append (len 3)", 2),
        ("num = 101", ["2", "3", "7", "101"], "append (len 4)", 3),
        ("num = 18", ["2", "3", "7", "18"], "replace tails[3]", 3),
    ]
    for r, (lbl, arr, note, hi) in enumerate(rows):
        y = 106 + r * 30
        b.append(f'  <text class="monob" x="34" y="{y+18}">{lbl}</text>')
        for c, val in enumerate(arr):
            x = 152 + c * 74
            cls = "m-teal" if c == hi else "c-blue"
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="64" height="24" rx="5"/>')
            b.append(f'  <text class="monob" x="{x+32}" y="{y+16}" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="476" y="{y+17}">{note}</text>')
    b.append('  <rect class="c-teal" x="28" y="346" width="744" height="24" rx="6"/>')
    b.append('  <text class="monob t-teal" x="400" y="362" text-anchor="middle">Invariant: tails[k] is strictly increasing -&gt; binary search lower_bound in O(log n) =&gt; O(n log n) total</text>')
    write_pair("ch02_lis_patience_tails", H, "Longest Increasing Subsequence: Patience-Sorting Tails Invariant",
               "Maintaining the minimum possible tail value for each length k + 1 eliminates the O(n) predecessor scan", b)


def gen_knapsack_direction():
    H = 360
    b = []
    # Top row: 0/1 Knapsack backward sweep
    b.append('  <text class="monob t-blue" x="28" y="92">1. 0/1 Knapsack (item w = 2, v = 3): Backward Capacity Sweep (c = 6 down to 2)</text>')
    for c in range(7):
        x = 36 + c * 104
        cls = "m-blue" if c == 5 else ("c-teal" if c == 3 else "c-gray")
        b.append(f'  <rect class="{cls}" x="{x}" y="106" width="88" height="44" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+44}" y="126" text-anchor="middle">dp[{c}]</text>')
        tag = "prev row" if c <= 3 else ("updated" if c >= 5 else "prev row")
        b.append(f'  <text class="small muted" x="{x+44}" y="143" text-anchor="middle">{tag}</text>')
    b.append('  <path class="w-blue" d="M 392 152 Q 496 184 596 152" stroke-width="2"/>')
    b.append('  <text class="small t-blue" x="496" y="182" text-anchor="middle">dp[5] reads untouched dp[3] from previous item i-1 (each item used at most once)</text>')

    # Bottom row: Unbounded Knapsack forward sweep
    b.append('  <text class="monob t-amber" x="28" y="218">2. Unbounded Knapsack (item w = 2, v = 3): Forward Capacity Sweep (c = 2 up to 6)</text>')
    for c in range(7):
        x = 36 + c * 104
        cls = "m-amber" if c == 5 else ("c-amber" if c == 3 else "c-gray")
        b.append(f'  <rect class="{cls}" x="{x}" y="232" width="88" height="44" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+44}" y="252" text-anchor="middle">dp[{c}]</text>')
        tag = "curr row" if c <= 5 else "pending"
        b.append(f'  <text class="small muted" x="{x+44}" y="269" text-anchor="middle">{tag}</text>')
    b.append('  <path class="w-amber" d="M 392 278 Q 496 310 596 278" stroke-width="2"/>')
    b.append('  <text class="small t-amber" x="496" y="308" text-anchor="middle">dp[5] reads already-updated dp[3] from current item i (item may be reused arbitrarily)</text>')

    b.append('  <text class="mono muted" x="400" y="342" text-anchor="middle">Single loop-direction reversal encodes the entire structural difference between 0/1 and Unbounded Knapsack.</text>')
    write_pair("ch02_knapsack_direction", H, "Rolling-Array Scan Direction: 0/1 vs. Unbounded Knapsack",
               "Loop direction determines whether dp[c - w] holds the previous row (i - 1) or the current row (i)", b)


def gen_edit_distance_trace():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Complete DP Matrix &amp; Optimal Back-Pointer Path: "horse" -&gt; "ros" (distance = 3)</text>')
    cols = ['""', '"r"', '"o"', '"s"']
    rows = ['""', '"h"', '"o"', '"r"', '"s"', '"e"']
    mat = [
        [0, 1, 2, 3],
        [1, 1, 2, 3],
        [2, 2, 1, 2],
        [3, 2, 2, 2],
        [4, 3, 3, 2],
        [5, 4, 4, 3],
    ]
    path = {(0, 0), (1, 1), (2, 1), (3, 1), (4, 2), (5, 3)}
    # Better canonical path: (0,0)->(1,1)[replace h->r]->(2,2)[match o]->(3,2)[del r]->(4,3)[match s]->(5,3)[del e]
    path = {(0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (5, 3)}
    x0, y0, cw, ch = 104, 126, 74, 36
    for j, cl in enumerate(cols):
        b.append(f'  <text class="monob muted" x="{x0 + j*cw + cw//2}" y="{y0 - 10}" text-anchor="middle">{cl}</text>')
    for i, rl in enumerate(rows):
        b.append(f'  <text class="monob muted" x="{x0 - 20}" y="{y0 + i*ch + 23}" text-anchor="end">{rl}</text>')
        for j in range(4):
            x = x0 + j * cw
            y = y0 + i * ch
            cls = "m-teal" if (i, j) in path else "c-gray"
            b.append(f'  <rect class="{cls}" x="{x+3}" y="{y+3}" width="{cw-6}" height="{ch-6}" rx="6"/>')
            b.append(f'  <text class="monob" x="{x+cw//2}" y="{y+23}" text-anchor="middle">{mat[i][j]}</text>')

    # Right side: Legend of transitions
    b.append('  <rect class="c-blue" x="430" y="126" width="342" height="216" rx="10"/>')
    b.append('  <text class="monob t-blue" x="448" y="152">Optimal Operation Trace (3 edits)</text>')
    steps = [
        ("(0,0) -&gt; (1,1): replace 'h' with 'r'", "cost +1 (diag)"),
        ("(1,1) -&gt; (2,2): match 'o' == 'o'", "cost +0 (diag)"),
        ("(2,2) -&gt; (3,2): delete 'r'", "cost +1 (down)"),
        ("(3,2) -&gt; (4,3): match 's' == 's'", "cost +0 (diag)"),
        ("(4,3) -&gt; (5,3): delete 'e'", "cost +1 (down)"),
    ]
    for idx, (s1, s2) in enumerate(steps):
        yy = 180 + idx * 30
        b.append(f'  <text class="mono" x="448" y="{yy}">{s1}</text>')
        b.append(f'  <text class="small muted" x="756" y="{yy}" text-anchor="end">{s2}</text>')
    write_pair("ch02_edit_distance_trace", H, "Minimum Edit Distance: DP Table and Optimal Alignment",
               "Diagonal moves consume both prefixes; vertical moves delete from word1; horizontal moves insert from word2", b)


def gen_burst_balloons_interval():
    H = 360
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Why Choosing the LAST Balloon k Decouples Subintervals (left, k) and (k, right)</text>')
    # Array with sentinels
    arr = ["1", "3", "1", "5", "8", "1"]
    for idx, val in enumerate(arr):
        x = 80 + idx * 108
        cls = "c-gray" if idx in (0, 5) else ("m-amber" if idx == 3 else "c-blue")
        b.append(f'  <rect class="{cls}" x="{x}" y="112" width="84" height="44" rx="8"/>')
        b.append(f'  <text class="monob" x="{x+42}" y="138" text-anchor="middle">{val}</text>')
        lbl = "sentinel" if idx in (0, 5) else ("last k=3" if idx == 3 else f"idx {idx}")
        b.append(f'  <text class="small muted" x="{x+42}" y="172" text-anchor="middle">{lbl}</text>')

    # Subinterval boxes
    b.append('  <rect class="c-teal" x="80" y="196" width="300" height="58" rx="9"/>')
    b.append('  <text class="monob t-teal" x="230" y="220" text-anchor="middle">Left Subproblem dp[0][3]</text>')
    b.append('  <text class="small muted" x="230" y="240" text-anchor="middle">bursts (3, 1) with intact walls arr[0]=1, arr[3]=5</text>')

    b.append('  <rect class="c-purple" x="424" y="196" width="296" height="58" rx="9"/>')
    b.append('  <text class="monob t-purple" x="572" y="220" text-anchor="middle">Right Subproblem dp[3][5]</text>')
    b.append('  <text class="small muted" x="572" y="240" text-anchor="middle">bursts (8) with intact walls arr[3]=5, arr[5]=1</text>')

    b.append('  <rect class="c-amber" x="28" y="276" width="744" height="62" rx="9"/>')
    b.append('  <text class="monob t-amber" x="46" y="302">Final Burst Gain for k = 3:  arr[0] * arr[3] * arr[5] = 1 * 5 * 1 = 5</text>')
    b.append('  <text class="mono muted" x="46" y="324">Recurrence: dp[i][j] = max over i &lt; k &lt; j of (dp[i][k] + arr[i]*arr[k]*arr[j] + dp[k][j])</text>')
    write_pair("ch02_burst_balloons_interval", H, "Burst Balloons: Last-Burst Independence Invariant",
               "Keeping balloon k intact until the end freezes the boundaries of both subintervals (i, k) and (k, j)", b)


def gen_maximal_square_bottleneck():
    H = 360
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Geometric Bottleneck Proof: Why dp[i][j] = 1 + min(top, left, top-left)</text>')
    # Draw 3x3 grid showing top=2, left=2, top-left=1 -> min=1 -> dp[i][j]=2
    cells = [
        (0, 0, "0", "c-red"),  (1, 0, "1", "c-blue"), (2, 0, "1", "c-blue"),
        (0, 1, "1", "c-teal"), (1, 1, "1", "c-blue"), (2, 1, "2", "c-blue"),
        (0, 2, "1", "c-teal"), (1, 2, "2", "c-teal"), (2, 2, "2", "m-amber"),
    ]
    x0, y0, s = 76, 114, 68
    for cx, cy, val, cls in cells:
        x = x0 + cx * s
        y = y0 + cy * s
        b.append(f'  <rect class="{cls}" x="{x+3}" y="{y+3}" width="{s-6}" height="{s-6}" rx="8"/>')
        b.append(f'  <text class="monob" x="{x+s//2}" y="{y+40}" text-anchor="middle">{val}</text>')
    b.append('  <text class="small t-red" x="110" y="130" text-anchor="middle">hole</text>')
    b.append('  <text class="small t-amber" x="246" y="310" text-anchor="middle">(i, j)</text>')

    # Right explanation box
    b.append('  <rect class="c-gray" x="330" y="114" width="442" height="204" rx="10"/>')
    b.append('  <text class="monob" x="350" y="144">Three Neighboring Maximal Squares Meet at (i, j):</text>')
    b.append('  <text class="mono t-blue" x="350" y="176">top      dp[i-1][j]   = 2   (covers rows i-2..i-1)</text>')
    b.append('  <text class="mono t-teal" x="350" y="204">left     dp[i][j-1]   = 2   (covers cols j-2..j-1)</text>')
    b.append('  <text class="mono t-red"  x="350" y="232">top-left dp[i-1][j-1] = 1   (blocked by 0 at (0,0))</text>')
    b.append('  <line class="hair" x1="350" y1="250" x2="752" y2="250"/>')
    b.append('  <text class="monob t-amber" x="350" y="278">dp[i][j] = 1 + min(2, 2, 1) = 2  (area = 4)</text>')
    b.append('  <text class="small muted" x="350" y="302">Any larger square of side 3 requires all three neighbors &gt;= 2.</text>')
    write_pair("ch02_maximal_square_bottleneck", H, "Maximal Square: Three-Neighbor Geometric Bottleneck",
               "A missing 1 in the top-left corner caps the square ending at (i, j) even when top and left reach 2", b)


def main():
    gen_pattern_primer_dag()
    gen_lis_patience_tails()
    gen_knapsack_direction()
    gen_edit_distance_trace()
    gen_burst_balloons_interval()
    gen_maximal_square_bottleneck()
    print("Generated 6 secondary Light + Dark SVG pairs in src/figures/ and src/figures/dark/")


if __name__ == "__main__":
    main()
