#!/usr/bin/env python3
"""Bespoke, textbook-grade Light + Dark Material Design SVG diagrams for
Chapter 1 (Binary Search) and Chapter 2 (Dynamic Programming) core algorithms.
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


def gen_koko():
    H = 420
    b = []
    # Top: Monotone predicate bar k = 1..11
    b.append('  <text class="monob t-blue" x="28" y="90">1. Monotone Feasibility Predicate P(k) over Speed Domain [1 .. 11]</text>')
    for k in range(1, 12):
        x = 28 + (k - 1) * 68
        ok = k >= 4
        cls = "m-teal" if k == 4 else ("c-teal" if ok else "c-red")
        tcls = "t-teal" if ok else "t-red"
        b.append(f'  <rect class="{cls}" x="{x}" y="102" width="60" height="44" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+30}" y="122" text-anchor="middle">k={k}</text>')
        b.append(f'  <text class="small {tcls}" x="{x+30}" y="139" text-anchor="middle">{"T" if ok else "F"}</text>')
    b.append('  <text class="monob t-teal" x="262" y="164" text-anchor="middle">^ first true (answer = 4)</text>')

    # Middle: Side-by-side pile slicing comparison k=3 (fails: 10h) vs k=4 (passes: 8h)
    b.append('  <text class="monob t-red" x="28" y="196">2a. Speed k = 3 (Infeasible: 1 + 2 + 3 + 4 = 10h &gt; 8h)</text>')
    b.append('  <text class="monob t-teal" x="424" y="196">2b. Speed k = 4 (Optimal: 1 + 2 + 2 + 3 = 8h &lt;= 8h)</text>')
    piles = [3, 6, 7, 11]
    h3 = [1, 2, 3, 4]
    h4 = [1, 2, 2, 3]
    for idx, (p, c3, c4) in enumerate(zip(piles, h3, h4)):
        # Left panel (k=3)
        x1 = 36 + idx * 88
        bh = p * 9
        b.append(f'  <rect class="c-red" x="{x1}" y="{310-bh}" width="66" height="{bh}" rx="6"/>')
        b.append(f'  <text class="monob" x="{x1+33}" y="{310-bh-6}" text-anchor="middle">{p} ({c3}h)</text>')
        # Right panel (k=4)
        x2 = 432 + idx * 88
        b.append(f'  <rect class="c-teal" x="{x2}" y="{310-bh}" width="66" height="{bh}" rx="6"/>')
        b.append(f'  <text class="monob" x="{x2+33}" y="{310-bh-6}" text-anchor="middle">{p} ({c4}h)</text>')
    b.append('  <line class="hair" x1="28" y1="312" x2="380" y2="312"/>')
    b.append('  <line class="hair" x1="424" y1="312" x2="772" y2="312"/>')

    # Bottom: Halving trace
    b.append('  <rect class="c-blue" x="28" y="334" width="744" height="66" rx="9"/>')
    b.append('  <text class="monob t-blue" x="46" y="358">Interval Halving: [1, 11] -&gt; mid=6 (6h OK) -&gt; [1, 6] -&gt; mid=3 (10h NO) -&gt; [4, 6] -&gt; mid=5 (8h OK) -&gt; [4, 5] -&gt; 4</text>')
    b.append('  <text class="mono muted" x="46" y="382">Time: O(n log max(piles))  |  Space: O(1)  |  Ceiling hours per pile: (pile + k - 1) / k</text>')
    write_pair("ch01_koko_eating_bananas", H, "Koko Eating Bananas: Monotone Speed Bisection",
               "piles = [3, 6, 7, 11], h = 8  |  First feasible speed k* = 4", b)


def gen_rotated_min():
    H = 380
    b = []
    vals = [4, 5, 6, 7, 0, 1, 2]
    b.append('  <text class="monob t-blue" x="28" y="90">Two Sorted Ramps Separated by a Single Rotation Cliff</text>')
    for i, v in enumerate(vals):
        x = 56 + i * 98
        bh = 26 + v * 16
        y = 248 - bh
        is_pivot = (v == 0)
        cls = "m-teal" if is_pivot else ("c-blue" if i < 4 else "c-teal")
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="70" height="{bh}" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+35}" y="{y-8}" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x+35}" y="266" text-anchor="middle">[{i}]</text>')
    # Cliff divider between index 3 and 4
    b.append('  <line class="w-red" x1="434" y1="98" x2="434" y2="254" stroke-width="2.4" stroke-dasharray="5 4"/>')
    b.append('  <text class="monob t-red" x="434" y="92" text-anchor="middle">rotation cliff</text>')
    b.append('  <text class="monob t-blue" x="91" y="286" text-anchor="middle">L=0</text>')
    b.append('  <text class="monob t-purple" x="385" y="286" text-anchor="middle">mid=3 (7 &gt; 2)</text>')
    b.append('  <text class="monob t-teal" x="679" y="286" text-anchor="middle">R=6</text>')
    b.append('  <rect class="c-purple" x="28" y="302" width="744" height="58" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="325">Decision Rule: compare nums[mid] vs nums[right]</text>')
    b.append('  <text class="mono" x="46" y="346">nums[mid] &gt; nums[right] =&gt; mid is on high ramp, minimum lies strictly right (L = mid + 1); else R = mid.</text>')
    write_pair("ch01_find_minimum_in_rotated_sorted_array", H, "Find Minimum in Rotated Sorted Array: Ramp Geometry",
               "nums = [4, 5, 6, 7, 0, 1, 2]  |  Comparing against nums[right] identifies which ramp holds mid", b)


def gen_lis():
    H = 470
    b = []
    nums = [10, 9, 2, 5, 3, 7, 101, 18]
    dp = [1, 1, 1, 2, 2, 3, 4, 4]
    b.append('  <text class="monob t-blue" x="28" y="90">Approach 2 (O(n^2) DP): dp[i] = 1 + max(dp[j]) over all j &lt; i with nums[j] &lt; nums[i]</text>')
    for i, (v, d) in enumerate(zip(nums, dp)):
        x = 34 + i * 92
        hi = i in (2, 4, 5, 7)
        cls = "m-teal" if hi else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x}" y="114" width="76" height="54" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+38}" y="136" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x+38}" y="156" text-anchor="middle">dp[{i}]={d}</text>')
    # Optimal chain arcs: 2 -> 3 -> 7 -> 18 (indices 2 -> 4 -> 5 -> 7)
    for u, v in [(2, 4), (4, 5), (5, 7)]:
        x1 = 34 + u * 92 + 38
        x2 = 34 + v * 92 + 38
        b.append(f'  <path class="w-teal" d="M {x1} 170 Q {(x1+x2)//2} 206 {x2} 170" stroke-width="2.2"/>')
    b.append('  <text class="monob t-teal" x="450" y="212" text-anchor="middle">Optimal chain of length 4: 2 -&gt; 3 -&gt; 7 -&gt; 18</text>')

    # Bottom half: Patience Sorting TreeSet / BTreeSet evolution
    b.append('  <text class="monob t-purple" x="28" y="246">Approach 3 (O(n log n) Patience Sorting with TreeSet / BTreeSet): Replace ceiling(num) or Append</text>')
    evo = [
        ("num=10", "{10}", "insert"),
        ("num=9",  "{9}", "ceil(9)=10 -> replace"),
        ("num=2",  "{2}", "ceil(2)=9 -> replace"),
        ("num=5",  "{2, 5}", "no ceil -> extend"),
        ("num=3",  "{2, 3}", "ceil(3)=5 -> replace"),
        ("num=7",  "{2, 3, 7}", "no ceil -> extend"),
        ("num=101","{2, 3, 7, 101}", "no ceil -> extend"),
        ("num=18", "{2, 3, 7, 18}", "ceil=101 -> repl (4)"),
    ]
    for idx, (inp, st, act) in enumerate(evo):
        col = idx // 4
        row = idx % 4
        x = 28 + col * 378
        y = 260 + row * 38
        cls = "c-teal" if idx == 7 else "c-purple"
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="366" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{x+10}" y="{y+20}">{inp:<7}</text>')
        b.append(f'  <text class="mono" x="{x+82}" y="{y+20}">{st:<15} {act}</text>')
    b.append('  <rect class="c-blue" x="28" y="418" width="744" height="34" rx="8"/>')
    b.append('  <text class="mono" x="46" y="440">Invariant: k-th smallest element in TreeSet is the minimum possible tail of any LIS of length k.</text>')
    write_pair("ch02_longest_increasing_subsequence", H, "Longest Increasing Subsequence: DP DAG vs. TreeSet Patience Sorting",
               "nums = [10, 9, 2, 5, 3, 7, 101, 18]  |  O(n^2) DP table vs. O(n log n) TreeSet / BTreeSet", b)


def gen_coin_change():
    H = 340
    b = []
    dp = ["0", "1", "1", "2", "2", "1", "2", "2", "3", "3", "2", "3"]
    b.append('  <text class="monob t-blue" x="28" y="90">1D DP Table: dp[a] = 1 + min(dp[a - c]) for coins = [1, 2, 5], amount = 11</text>')
    for a, v in enumerate(dp):
        x = 28 + a * 62
        hi = a in (0, 5, 10, 11)
        cls = "m-teal" if a == 11 else ("c-teal" if hi else "c-blue")
        b.append(f'  <rect class="{cls}" x="{x}" y="124" width="54" height="48" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+27}" y="148" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x+27}" y="166" text-anchor="middle">a={a}</text>')
    # Jump arcs into a=11 from a=10 (-1), a=9 (-2), a=6 (-5)
    for src, lbl, arc_y, tone in [(10, "-1 (dp[10]=2)", 202, "w-teal"), (9, "-2 (dp[9]=3)", 226, "w-purple"), (6, "-5 (dp[6]=2)", 250, "w-amber")]:
        x1 = 28 + src * 62 + 27
        x2 = 28 + 11 * 62 + 27
        b.append(f'  <path class="{tone}" d="M {x1} 174 Q {(x1+x2)//2} {arc_y} {x2} 174" stroke-width="2"/>')
    b.append('  <text class="monob t-teal" x="560" y="242" text-anchor="middle">dp[11] = 1 + min(dp[10]=2, dp[9]=3, dp[6]=2) = 3</text>')
    b.append('  <rect class="c-purple" x="28" y="268" width="744" height="52" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="290">Optimal Reconstruction: 0 (+5) -&gt; 5 (+5) -&gt; 10 (+1) -&gt; 11  (3 coins total)</text>')
    b.append('  <text class="mono muted" x="46" y="310">Time: O(amount · |coins|)  |  Space: O(amount)  |  Initialize unreachable states to amount + 1.</text>')
    write_pair("ch02_coin_change", H, "Coin Change: Unbounded Subproblem Jump Graph",
               "coins = [1, 2, 5], amount = 11  |  Each state relaxes from a - 1, a - 2, and a - 5", b)


def gen_edit_distance():
    H = 420
    b = []
    w1, w2 = " horse", " ros"
    mat = [
        [0, 1, 2, 3],
        [1, 1, 2, 3],
        [2, 2, 1, 2],
        [3, 2, 2, 2],
        [4, 3, 3, 2],
        [5, 4, 4, 3],
    ]
    path = {(0, 0), (1, 1), (2, 2), (3, 2), (4, 3), (5, 3)}
    b.append('  <text class="monob t-blue" x="28" y="90">2D Levenshtein Table: "horse" -&gt; "ros" (Optimal Distance = 3)</text>')
    ox, oy, cw, ch = 104, 126, 76, 40
    for c, ch2 in enumerate(w2):
        b.append(f'  <text class="monob t-purple" x="{ox + c*cw + cw/2:.0f}" y="116" text-anchor="middle">{"eps" if c==0 else ch2}</text>')
    for r, ch1 in enumerate(w1):
        b.append(f'  <text class="monob t-purple" x="78" y="{oy + r*ch + 25}" text-anchor="end">{"eps" if r==0 else ch1}</text>')
        for c in range(4):
            x, y = ox + c * cw, oy + r * ch
            cls = "m-teal" if (r, c) == (5, 3) else ("c-teal" if (r, c) in path else "c-gray")
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{cw-6}" height="{ch-6}" rx="6"/>')
            b.append(f'  <text class="monob" x="{x+(cw-6)/2:.0f}" y="{y+22}" text-anchor="middle">{mat[r][c]}</text>')
    # Right side legend explaining the 3 transitions + alignment
    b.append('  <rect class="c-blue" x="436" y="126" width="336" height="234" rx="10"/>')
    b.append('  <text class="monob t-blue" x="454" y="154">State Transition Rules</text>')
    b.append('  <text class="mono" x="454" y="182">If w1[i-1] == w2[j-1]:</text>')
    b.append('  <text class="monob t-teal" x="470" y="202">dp[i][j] = dp[i-1][j-1]  (free match)</text>')
    b.append('  <text class="mono" x="454" y="232">Else 1 + min of 3 moves:</text>')
    b.append('  <text class="mono" x="470" y="254">• dp[i-1][j-1]  Replace</text>')
    b.append('  <text class="mono" x="470" y="274">• dp[i-1][j]    Delete from w1</text>')
    b.append('  <text class="mono" x="470" y="294">• dp[i][j-1]    Insert into w1</text>')
    b.append('  <text class="monob t-teal" x="454" y="330">Optimal edits: h-&gt;r, del r, del e (3)</text>')
    b.append('  <text class="mono muted" x="28" y="396">Time: O(m · n)  |  Space: O(m · n), collapsible to O(min(m, n)) with rolling rows.</text>')
    write_pair("ch02_minimum_edit_distance", H, "Minimum Edit Distance: 2D Alignment Matrix",
               'Transform "horse" into "ros" using minimum Replace, Delete, and Insert operations', b)


def main():
    gen_koko()
    gen_rotated_min()
    gen_lis()
    gen_coin_change()
    gen_edit_distance()
    print("Generated 5 bespoke textbook-grade Light + Dark SVGs for Ch 01 and Ch 02.")


if __name__ == "__main__":
    main()
