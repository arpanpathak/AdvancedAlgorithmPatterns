#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 14
(Sorting & Order Statistics) using tools/figkit.py.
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


def cell_row(x0, y0, vals, tones, cw=48, ch=36, gap=6):
    out = []
    for idx, (val, tone) in enumerate(zip(vals, tones)):
        cx = x0 + idx * (cw + gap)
        out.append(f'  <rect class="c-{tone}" x="{cx}" y="{y0}" width="{cw}" height="{ch}" rx="7"/>')
        out.append(f'  <text class="monob" x="{cx + cw/2:.1f}" y="{y0 + 23}" text-anchor="middle">{escape(str(val))}</text>')
    return out


def gen_merge_sort_trace():
    H = 430
    b = []

    # Top panel: Two-pointer merge of L=[27, 38, 43] and R=[3, 9, 10, 82]
    b.append('  <text class="monob t-blue" x="28" y="92">1. Top-Level Two-Pointer Merge: L = [27, 38, 43]  +  R = [3, 9, 10, 82]</text>')

    # L array
    b.append('  <text class="small muted" x="40" y="128">L (left):</text>')
    b.extend(cell_row(108, 106, [27, 38, 43], ["blue", "blue", "blue"], cw=52, ch=34, gap=8))
    b.append('  <text class="small t-blue" x="134" y="155" text-anchor="middle">i = 0</text>')

    # R array
    b.append('  <text class="small muted" x="348" y="128">R (right):</text>')
    b.extend(cell_row(422, 106, [3, 9, 10, 82], ["teal", "teal", "teal", "amber"], cw=52, ch=34, gap=8))
    b.append('  <text class="small t-teal" x="448" y="155" text-anchor="middle">j = 0..2 (&lt; 27)</text>')
    b.append('  <text class="small t-amber" x="628" y="155" text-anchor="middle">j = 3</text>')

    # Arrows down to output
    b.append(arrow(498, 160, 210, 194, "teal"))
    b.append(arrow(194, 160, 410, 194, "blue"))
    b.append(arrow(628, 160, 560, 194, "amber"))

    # Merged output A
    b.append('  <text class="small muted" x="40" y="218">Output A:</text>')
    b.extend(cell_row(108, 196, [3, 9, 10, 27, 38, 43, 82],
                      ["teal", "teal", "teal", "blue", "blue", "blue", "amber"], cw=64, ch=36, gap=8))
    b.append('  <text class="small muted" x="108" y="248">Step 1..3: R[0..2] &lt; L[0]=27</text>')
    b.append('  <text class="small muted" x="326" y="248">Step 4..6: L[0..2] &lt;= R[3]=82</text>')
    b.append('  <text class="small muted" x="556" y="248">Tail copy R[3]</text>')

    # Bottom panel: Work per recursion level
    b.append('  <line class="hair" x1="28" y1="268" x2="772" y2="268"/>')
    b.append('  <text class="monob t-purple" x="28" y="294">2. Balanced Recursion Tree Work Accounting (n = 7)</text>')

    levels = [
        ("Level 0", "1 merge of size 7", "7 comparisons/writes", "c-purple", 108, 490),
        ("Level 1", "2 merges of sizes 3, 4", "3 + 4 = 7 writes", "c-blue", 108, 490),
        ("Level 2", "4 merges of sizes 1, 2, 2, 2", "1 + 2 + 2 + 2 = 7 writes", "c-teal", 108, 490),
    ]
    for idx, (lvl, desc, cost, cls, bx, bw) in enumerate(levels):
        yy = 308 + idx * 32
        b.append(f'  <text class="monob muted" x="28" y="{yy + 18}">{lvl}</text>')
        b.append(f'  <rect class="{cls}" x="{bx}" y="{yy}" width="{bw}" height="24" rx="6"/>')
        b.append(f'  <text class="small" x="{bx + 12}" y="{yy + 16}">{desc}</text>')
        b.append(f'  <text class="monob t-green" x="614" y="{yy + 16}">{cost}</text>')

    b.append('  <text class="small muted" x="28" y="416">Total work = O(n) per level x ceil(log2 n) levels = Theta(n log n) in best, average, and worst cases.</text>')

    write_pair(
        "ch14_merge_sort_trace",
        H,
        "Merge Sort: Two-Pointer Merge and Per-Level Work Invariant",
        "Each merge scans sorted fronts in O(m); summing across every recursion level yields Theta(n log n)",
        b,
    )


def gen_kth_largest_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Lomuto Partition Invariant on nums[left..right] (pivot swapped to right)</text>')

    # Invariant bar
    b.append('  <rect class="c-green" x="28" y="106" width="210" height="44" rx="8"/>')
    b.append('  <text class="monob" x="133" y="125" text-anchor="middle">[left .. i-1]</text>')
    b.append('  <text class="small t-green" x="133" y="142" text-anchor="middle">&lt;= pivot</text>')

    b.append('  <rect class="c-amber" x="246" y="106" width="210" height="44" rx="8"/>')
    b.append('  <text class="monob" x="351" y="125" text-anchor="middle">[i .. j-1]</text>')
    b.append('  <text class="small t-amber" x="351" y="142" text-anchor="middle">&gt; pivot</text>')

    b.append('  <rect class="c-gray" x="464" y="106" width="186" height="44" rx="8"/>')
    b.append('  <text class="monob" x="557" y="125" text-anchor="middle">[j .. right-1]</text>')
    b.append('  <text class="small muted" x="557" y="142" text-anchor="middle">unexamined</text>')

    b.append('  <rect class="c-purple" x="658" y="106" width="114" height="44" rx="8"/>')
    b.append('  <text class="monob" x="715" y="125" text-anchor="middle">right</text>')
    b.append('  <text class="small t-purple" x="715" y="142" text-anchor="middle">pivot</text>')

    b.append('  <line class="hair" x1="28" y1="168" x2="772" y2="168"/>')
    b.append('  <text class="monob t-teal" x="28" y="192">One-Sided Pruning Trace: nums = [3, 2, 1, 5, 6, 4], k = 2 -&gt; target = n - k = 4</text>')

    rows = [
        ("Iter 1: [0..5]", [3, 2, 1, 5, 4, 6], ["blue", "blue", "blue", "blue", "blue", "purple"],
         "pivot=6 lands at idx 5 &gt; 4 -&gt; right = 4"),
        ("Iter 2: [0..4]", [1, 2, 3, 5, 4, 6], ["gray", "purple", "blue", "blue", "blue", "gray"],
         "pivot=2 lands at idx 1 &lt; 4 -&gt; left = 2"),
        ("Iter 3: [2..4]", [1, 2, 3, 4, 5, 6], ["gray", "gray", "blue", "blue", "green", "gray"],
         "pivot=5 lands at idx 4 == target -&gt; return 5"),
    ]
    for r_idx, (lbl, vals, tones, note) in enumerate(rows):
        yy = 210 + r_idx * 56
        b.append(f'  <text class="monob muted" x="28" y="{yy + 23}">{lbl}</text>')
        b.extend(cell_row(164, yy, vals, tones, cw=44, ch=36, gap=6))
        b.append(f'  <text class="small" x="476" y="{yy + 23}">{note}</text>')

    # Index labels under last row
    for idx in range(6):
        cx = 164 + idx * 50 + 22
        tone_cls = "t-green" if idx == 4 else "muted"
        b.append(f'  <text class="small {tone_cls}" x="{cx}" y="376" text-anchor="middle">idx {idx}</text>')

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="390" width="744" height="36" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="413">Expected work = n + n/2 + n/4 + ... = O(n); gray cells are permanently discarded without sorting.</text>')

    write_pair(
        "ch14_kth_largest_element_trace",
        H,
        "Randomized Quickselect: Lomuto Invariant and Search-Space Pruning",
        "Each partition fixes one pivot at its final sorted rank and discards the entire opposite half",
        b,
    )


def gen_russian_doll_trace():
    H = 430
    b = []

    # Left panel: Why ascending height fails
    b.append('  <rect class="c-red" x="28" y="84" width="356" height="148" rx="10"/>')
    b.append('  <text class="monob t-red" x="44" y="108">TRAP: Sort (width asc, height asc)</text>')
    b.extend(cell_row(44, 122, ["[2,3]", "[5,4]", "[6,4]", "[6,7]"],
                      ["gray", "gray", "red", "red"], cw=74, ch=34, gap=8))
    b.append('  <text class="small muted" x="44" y="176">Heights: 3, 4, 4, 7  -&gt; LIS picks [6,4] then [6,7]!</text>')
    b.append('  <text class="small t-red" x="44" y="198">Illegal: both have width 6 (not strictly smaller).</text>')
    b.append('  <text class="small muted" x="44" y="218">Tie-breaker failed to block equal-width nesting.</text>')

    # Right panel: Why descending height succeeds
    b.append('  <rect class="c-green" x="416" y="84" width="356" height="148" rx="10"/>')
    b.append('  <text class="monob t-green" x="432" y="108">FIX: Sort (width asc, height desc)</text>')
    b.extend(cell_row(432, 122, ["[2,3]", "[5,4]", "[6,7]", "[6,4]"],
                      ["blue", "blue", "green", "amber"], cw=74, ch=34, gap=8))
    b.append('  <text class="small muted" x="432" y="176">Heights: 3, 4, 7, 4  -&gt; equal widths are non-increasing.</text>')
    b.append('  <text class="small t-green" x="432" y="198">At most ONE width-6 envelope can enter any strict LIS.</text>')
    b.append('  <text class="small muted" x="432" y="218">2D strict nesting reduces cleanly to 1D height LIS.</text>')

    # Bottom panel: Patience-sorting tails evolution
    b.append('  <line class="hair" x1="28" y1="248" x2="772" y2="248"/>')
    b.append('  <text class="monob t-purple" x="28" y="274">Patience-Sorting Tails Array Evolution (heights = [3, 4, 7, 4])</text>')

    steps = [
        ("1. h = 3", [3], ["blue"], "append (no tail >= 3)"),
        ("2. h = 4", [3, 4], ["blue", "blue"], "append (no tail >= 4)"),
        ("3. h = 7", [3, 4, 7], ["blue", "blue", "green"], "append -> length = 3"),
        ("4. h = 4", [3, 4, 7], ["blue", "amber", "green"], "replace tail 4 (length stays 3)"),
    ]
    for s_idx, (lbl, vals, tones, note) in enumerate(steps):
        col = s_idx % 2
        row = s_idx // 2
        sx = 28 + col * 380
        sy = 288 + row * 56
        b.append(f'  <text class="monob muted" x="{sx}" y="{sy + 22}">{lbl}</text>')
        b.extend(cell_row(sx + 84, sy, vals, tones, cw=40, ch=32, gap=6))
        b.append(f'  <text class="small muted" x="{sx + 228}" y="{sy + 21}">{note}</text>')

    b.append('  <text class="small t-purple" x="28" y="416">Invariant: tails[k] holds the minimum possible ending height of any strictly increasing chain of length k + 1.</text>')

    write_pair(
        "ch14_russian_doll_envelopes_trace",
        H,
        "Russian Doll Envelopes: Tie-Breaker Invariant and Patience Sorting",
        "Descending height on equal widths prevents illegal same-width nesting in the 1D height LIS",
        b,
    )


def gen_sort_colors_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Dutch National Flag 4-Region Loop Invariant (maintained before every iteration)</text>')

    # 4 regions bar
    b.append('  <rect class="c-blue" x="28" y="106" width="165" height="44" rx="8"/>')
    b.append('  <text class="monob" x="110" y="125" text-anchor="middle">[0 .. low-1]</text>')
    b.append('  <text class="small t-blue" x="110" y="142" text-anchor="middle">settled 0s</text>')

    b.append('  <rect class="c-teal" x="201" y="106" width="175" height="44" rx="8"/>')
    b.append('  <text class="monob" x="288" y="125" text-anchor="middle">[low .. i-1]</text>')
    b.append('  <text class="small t-teal" x="288" y="142" text-anchor="middle">settled 1s</text>')

    b.append('  <rect class="c-amber" x="384" y="106" width="215" height="44" rx="8"/>')
    b.append('  <text class="monob" x="491" y="125" text-anchor="middle">[i .. high]</text>')
    b.append('  <text class="small t-amber" x="491" y="142" text-anchor="middle">unexamined (shrinks by 1)</text>')

    b.append('  <rect class="c-red" x="607" y="106" width="165" height="44" rx="8"/>')
    b.append('  <text class="monob" x="689" y="125" text-anchor="middle">[high+1 .. n-1]</text>')
    b.append('  <text class="small t-red" x="689" y="142" text-anchor="middle">settled 2s</text>')

    b.append('  <line class="hair" x1="28" y1="168" x2="772" y2="168"/>')
    b.append('  <text class="monob t-purple" x="28" y="192">Pointer Progression on nums = [2, 0, 2, 1, 1, 0]</text>')

    states = [
        ("Start", [2, 0, 2, 1, 1, 0], ["amber", "amber", "amber", "amber", "amber", "amber"],
         "low=0, i=0, high=5 -> nums[0]=2: swap(0,5), high=4, i STAYS 0"),
        ("Step 2", [0, 0, 2, 1, 1, 2], ["blue", "amber", "amber", "amber", "amber", "red"],
         "nums[0]=0 -> swap(0,0), low=1, i=1; nums[1]=0 -> low=2, i=2"),
        ("Step 4", [0, 0, 2, 1, 1, 2], ["blue", "blue", "amber", "amber", "amber", "red"],
         "low=2, i=2, high=4 -> nums[2]=2: swap(2,4), high=3, i STAYS 2"),
        ("Done", [0, 0, 1, 1, 2, 2], ["blue", "blue", "teal", "teal", "red", "red"],
         "nums[2]=1, nums[3]=1 -> i=4 &gt; high=3: loop terminates"),
    ]
    for s_idx, (lbl, vals, tones, note) in enumerate(states):
        yy = 208 + s_idx * 46
        b.append(f'  <text class="monob muted" x="28" y="{yy + 22}">{lbl}</text>')
        b.extend(cell_row(100, yy, vals, tones, cw=38, ch=32, gap=6))
        b.append(f'  <text class="small" x="372" y="{yy + 21}">{note}</text>')

    b.append('  <rect class="c-gray" x="28" y="394" width="744" height="34" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="416">Why i stays on 2: incoming nums[high] is unexamined. On 0: incoming nums[low] is already known (1 or 0).</text>')

    write_pair(
        "ch14_sort_colors_trace",
        H,
        "Sort Colors: Dutch National Flag Four-Region Invariant",
        "Each iteration shrinks [i..high] by 1; only 2-swaps hold i stationary to inspect the incoming element",
        b,
    )


def gen_fenwick_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">1. Fenwick Tree (BIT) Responsibility Spans: tree[i] covers (i - (i &amp; -i), i]</text>')

    # Base array indices 1..8
    bx0, bw, bgap = 120, 68, 10
    for idx in range(1, 9):
        cx = bx0 + (idx - 1) * (bw + bgap)
        b.append(f'  <rect class="c-gray" x="{cx}" y="106" width="{bw}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{cx + bw/2:.1f}" y="125" text-anchor="middle">a[{idx}]</text>')
        b.append(f'  <text class="small muted" x="{cx + bw/2:.1f}" y="148" text-anchor="middle">{idx:04b}</text>')

    # Spans for tree[1..8]
    spans = [
        (1, 1, 1, "teal", 162),
        (3, 3, 1, "teal", 162),
        (5, 5, 1, "teal", 162),
        (7, 7, 1, "teal", 162),
        (2, 1, 2, "blue", 196),
        (6, 5, 2, "blue", 196),
        (4, 1, 4, "purple", 230),
        (8, 1, 8, "amber", 264),
    ]
    b.append('  <text class="small muted" x="28" y="180">LSB = 1:</text>')
    b.append('  <text class="small muted" x="28" y="214">LSB = 2:</text>')
    b.append('  <text class="small muted" x="28" y="248">LSB = 4:</text>')
    b.append('  <text class="small muted" x="28" y="282">LSB = 8:</text>')

    for t_idx, start_i, length, tone, yy in spans:
        sx = bx0 + (start_i - 1) * (bw + bgap)
        sw = length * bw + (length - 1) * bgap
        b.append(f'  <rect class="c-{tone}" x="{sx}" y="{yy}" width="{sw}" height="26" rx="6"/>')
        b.append(f'  <text class="monob" x="{sx + sw/2:.1f}" y="{yy + 18}" text-anchor="middle">tree[{t_idx}]</text>')

    # Bottom panel: Update vs Query bitwise paths
    b.append('  <line class="hair" x1="28" y1="306" x2="772" y2="306"/>')

    b.append('  <rect class="c-blue" x="28" y="320" width="358" height="104" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="344">2. Point Update: update(i = 3, +delta)</text>')
    b.append('  <text class="mono" x="44" y="368">i = 3 (0011) -&gt; +1 -&gt; 4 (0100)</text>')
    b.append('  <text class="mono" x="44" y="388">i = 4 (0100) -&gt; +4 -&gt; 8 (1000)</text>')
    b.append('  <text class="small muted" x="44" y="410">Touches every ancestor span covering a[3].</text>')

    b.append('  <rect class="c-green" x="414" y="320" width="358" height="104" rx="10"/>')
    b.append('  <text class="monob t-green" x="430" y="344">3. Prefix Query: query(i = 7) = sum(1..7)</text>')
    b.append('  <text class="mono" x="430" y="368">tree[7] (7..7) + tree[6] (5..6)</text>')
    b.append('  <text class="mono" x="430" y="388">+ tree[4] (1..4) -&gt; i = 0 stop</text>')
    b.append('  <text class="small muted" x="430" y="410">Strips lowest set bit: 7 -&gt; 6 -&gt; 4 -&gt; 0.</text>')

    write_pair(
        "ch14_segment_tree_and_fenwick_trace",
        H,
        "Fenwick Tree: Bitwise Responsibility Spans and O(log n) Jumps",
        "Each tree[i] aggregates the suffix of length (i & -i) ending at i; updates climb while queries strip LSBs",
        b,
    )


def main():
    gen_merge_sort_trace()
    gen_kth_largest_trace()
    gen_russian_doll_trace()
    gen_sort_colors_trace()
    gen_fenwick_trace()
    print("Generated 5 Chapter 14 secondary SVG pairs (Light + Dark).")


if __name__ == "__main__":
    main()
