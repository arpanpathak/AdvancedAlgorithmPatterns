#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 03
(Arrays, Two Pointers, and Matrices) using tools/figkit.py.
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


def gen_pattern_primer_elimination():
    H = 380
    b = []
    # Left panel: 4x4 pair elimination matrix
    b.append('  <text class="monob t-blue" x="28" y="92">1. Converging Pointers: Row/Column Pruning</text>')
    vals = [2, 7, 11, 15]
    gx, gy, cell = 72, 114, 52
    for j, v in enumerate(vals):
        b.append(f'  <text class="monob muted" x="{gx + j*cell + 24}" y="{gy - 8}" text-anchor="middle">{v}</text>')
    for i, vi in enumerate(vals):
        b.append(f'  <text class="monob muted" x="{gx - 18}" y="{gy + i*cell + 30}" text-anchor="middle">{vi}</text>')
        for j, vj in enumerate(vals):
            x = gx + j * cell
            y = gy + i * cell
            if i >= j:
                cls = "c-gray"
                txt = "-"
            elif i == 0 and j == 1:
                cls = "c-green"
                txt = "9*"
            elif j >= 2:
                cls = "c-red"
                txt = str(vi + vj)
            else:
                cls = "c-blue"
                txt = str(vi + vj)
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="46" height="46" rx="6"/>')
            b.append(f'  <text class="monob" x="{x+23}" y="{y+28}" text-anchor="middle">{txt}</text>')
    b.append('  <text class="small muted" x="28" y="340">Red columns pruned when sum &gt; 9; green hits target.</text>')
    b.append('  <text class="small muted" x="28" y="358">At most n - 1 steps across the n x n matrix.</text>')

    # Right panel: In-place partition 3-zone invariant
    rx = 390
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Read/Write Partition Invariant</text>')
    zones = [
        (rx, 128, 126, "c-green", "Committed [0, w)", "Valid prefix"),
        (rx + 132, 128, 116, "c-amber", "Gap [w, r)", "Overwritable"),
        (rx + 254, 128, 128, "c-blue", "Unseen [r, n)", "Pending scan"),
    ]
    for x, y, w, cls, top, bot in zones:
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="68" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="{y + 28}" text-anchor="middle">{escape(top)}</text>')
        b.append(f'  <text class="small muted" x="{x + w/2:.0f}" y="{y + 48}" text-anchor="middle">{escape(bot)}</text>')
    # Pointer labels
    b.append(f'  <text class="monob t-green" x="{rx + 129}" y="218" text-anchor="middle">write (w)</text>')
    b.append(f'  <text class="monob t-blue" x="{rx + 251}" y="218" text-anchor="middle">read (r)</text>')
    b.append(f'  <rect class="c-teal" x="{rx}" y="242" width="382" height="90" rx="9"/>')
    b.append(f'  <text class="monob t-teal" x="{rx + 16}" y="268">Loop Invariant: 0 &lt;= write &lt;= read &lt;= n</text>')
    b.append(f'  <text class="mono muted" x="{rx + 16}" y="292">1. pred(a[r]) true  -&gt; a[w] = a[r]; w++, r++</text>')
    b.append(f'  <text class="mono muted" x="{rx + 16}" y="314">2. pred(a[r]) false -&gt; r++ (gap expands)</text>')
    write_pair(
        "ch03_pattern_primer_elimination",
        H,
        "Search-Space Pruning vs. Three-Zone Partition Invariant",
        "Why converging pointers and read/write scans achieve O(n) time and O(1) space",
        b,
    )


def gen_product_except_self_passes():
    H = 380
    b = []
    nums = [1, 2, 3, 4]
    pass1 = [1, 1, 2, 6]
    pass2 = [24, 12, 8, 6]
    suffixes = [24, 12, 4, 1]

    rows = [
        ("Input nums[i]", nums, "c-gray", 104),
        ("Pass 1: ans[i] = prefix[0..i-1]", pass1, "c-blue", 174),
        ("Pass 2: ans[i] *= suffix (R -> L)", pass2, "c-green", 244),
    ]
    for label, arr, cls, y in rows:
        b.append(f'  <text class="monob" x="28" y="{y + 24}">{escape(label)}</text>')
        for i, v in enumerate(arr):
            x = 340 + i * 104
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="88" height="40" rx="7"/>')
            b.append(f'  <text class="monob" x="{x + 44}" y="{y + 25}" text-anchor="middle">{v}</text>')
            if y == 104:
                b.append(f'  <text class="small muted" x="{x + 44}" y="{y - 8}" text-anchor="middle">i = {i}</text>')
    b.append('  <rect class="c-purple" x="28" y="308" width="744" height="52" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="330">Scalar suffix evolution (i = 3 -&gt; 0):  1  -&gt;  4  -&gt;  12  -&gt;  24  (O(1) auxiliary space)</text>')
    b.append('  <text class="mono muted" x="44" y="349">Output ans = [1*24, 1*12, 2*4, 6*1] = [24, 12, 8, 6] without division.</text>')
    write_pair(
        "ch03_product_except_self_passes",
        H,
        "Product Except Self: Two-Pass In-Place Output Buffer",
        "Prefix products populate ans[] left to right; a single scalar suffix folds right to left",
        b,
    )


def gen_rotate_image_steps():
    H = 360
    b = []
    m0 = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    m1 = [[1, 4, 7], [2, 5, 8], [3, 6, 9]]
    m2 = [[7, 4, 1], [8, 5, 2], [9, 6, 3]]

    def draw_mat(mat, ox, oy, title, tone_fn):
        b.append(f'  <text class="monob" x="{ox + 78}" y="{oy - 12}" text-anchor="middle">{escape(title)}</text>')
        for r in range(3):
            for c in range(3):
                x = ox + c * 52
                y = oy + r * 52
                cls = tone_fn(r, c)
                b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="46" height="46" rx="6"/>')
                b.append(f'  <text class="monob" x="{x + 23}" y="{y + 28}" text-anchor="middle">{mat[r][c]}</text>')

    draw_mat(m0, 44, 114, "Original A[r][c]", lambda r, c: "c-gray" if r == c else ("c-blue" if r < c else "c-teal"))
    b.append('  <text class="monob t-purple" x="242" y="182" text-anchor="middle">Transpose</text>')
    b.append('  <text class="mono muted" x="242" y="200" text-anchor="middle">(r,c)&lt;-&gt;(c,r)</text>')
    draw_mat(m1, 318, 114, "Stage 1: A^T", lambda r, c: "c-gray" if r == c else ("c-teal" if r < c else "c-blue"))
    b.append('  <text class="monob t-purple" x="518" y="182" text-anchor="middle">Reverse</text>')
    b.append('  <text class="mono muted" x="518" y="200" text-anchor="middle">each row</text>')
    draw_mat(m2, 594, 114, "Stage 2: 90 deg CW", lambda r, c: "c-green")

    b.append('  <rect class="c-purple" x="28" y="292" width="744" height="48" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="314">Coordinate Proof: (r, c) --[transpose]--&gt; (c, r) --[row reverse]--&gt; (c, n - 1 - r)</text>')
    b.append('  <text class="mono muted" x="44" y="332">Only upper triangle (c &gt; r) is swapped during transpose to prevent double swaps.</text>')
    write_pair(
        "ch03_rotate_image_steps",
        H,
        "Rotate Image: Two-Stage In-Place Transformation",
        "Composing main-diagonal transposition with horizontal row reversal rotates 90 degrees clockwise",
        b,
    )


def gen_set_matrix_zeroes_lanes():
    H = 380
    b = []
    # 4x4 example showing row 0 and col 0 as marker lanes
    b.append('  <text class="monob t-blue" x="28" y="92">In-Place Marker Lanes (Row 0 and Col 0)</text>')
    labels = [
        ["(0,0)*", "c1=0", "c2", "c3=0"],
        ["r1", "1", "1", "0"],
        ["r2=0", "0", "1", "1"],
        ["r3", "1", "1", "1"],
    ]
    ox, oy = 48, 112
    for r in range(4):
        for c in range(4):
            x = ox + c * 74
            y = oy + r * 48
            if r == 0 and c == 0:
                cls = "c-red"
            elif r == 0 or c == 0:
                cls = "c-amber"
            elif labels[r][c] == "0":
                cls = "c-purple"
            else:
                cls = "c-gray"
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="66" height="40" rx="6"/>')
            b.append(f'  <text class="monob" x="{x + 33}" y="{y + 25}" text-anchor="middle">{escape(labels[r][c])}</text>')

    # Right side: Conflict & Order of Operations
    rx = 380
    b.append(f'  <rect class="c-red" x="{rx}" y="112" width="392" height="72" rx="8"/>')
    b.append(f'  <text class="monob t-red" x="{rx + 14}" y="136">Corner Conflict at (0, 0)</text>')
    b.append(f'  <text class="mono muted" x="{rx + 14}" y="156">matrix[0][0] stores Row 0 zero flag.</text>')
    b.append(f'  <text class="mono muted" x="{rx + 14}" y="174">Separate boolean col0 stores Col 0 flag.</text>')

    b.append(f'  <rect class="c-teal" x="{rx}" y="198" width="392" height="106" rx="8"/>')
    b.append(f'  <text class="monob t-teal" x="{rx + 14}" y="222">Strict 3-Phase Execution Order</text>')
    b.append(f'  <text class="mono muted" x="{rx + 14}" y="244">1. Scan: record flags in Row 0, Col 0, col0</text>')
    b.append(f'  <text class="mono muted" x="{rx + 14}" y="266">2. Zero interior [1..m-1][1..n-1] first</text>')
    b.append(f'  <text class="mono muted" x="{rx + 14}" y="288">3. Zero Row 0 and Col 0 last (preserve flags)</text>')

    b.append('  <text class="mono muted" x="28" y="346">Reusing boundary cells eliminates O(m + n) marker arrays, yielding O(1) auxiliary space.</text>')
    write_pair(
        "ch03_set_matrix_zeroes_lanes",
        H,
        "Set Matrix Zeroes: Boundary Marker Lanes and Corner Disambiguation",
        "Row 0 and Column 0 encode zero flags in place while a scalar boolean isolates Column 0",
        b,
    )


def gen_trapping_rain_water_trace():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Two-Pointer State Trace on height = [4, 2, 0, 3, 2, 5]</text>')
    headers = [("Step", 40), ("(L, R)", 110), ("h[L] vs h[R]", 200), ("lMax / rMax", 345), ("Commit", 475), ("Water", 665)]
    b.append('  <rect class="c-gray" x="28" y="106" width="744" height="32" rx="6"/>')
    for text, x in headers:
        b.append(f'  <text class="monob" x="{x}" y="127">{escape(text)}</text>')

    rows = [
        ("1", "(0, 5)", "4 <= 5", "4 / 0", "L=0: +0, lMax=4", "0"),
        ("2", "(1, 5)", "2 <= 5", "4 / 0", "L=1: +(4-2)=2", "2"),
        ("3", "(2, 5)", "0 <= 5", "4 / 0", "L=2: +(4-0)=4", "6"),
        ("4", "(3, 5)", "3 <= 5", "4 / 0", "L=3: +(4-3)=1", "7"),
        ("5", "(4, 5)", "2 <= 5", "4 / 0", "L=4: +(4-2)=2", "9"),
        ("6", "(5, 5)", "5 <= 5", "5 / 0", "L=5: +0, done", "9"),
    ]
    y = 144
    for idx, r in enumerate(rows):
        cls = "c-green" if idx == 5 else ("c-teal" if idx in (1, 2, 3, 4) else "c-blue")
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="30" rx="5"/>')
        for val, (_, x) in zip(r, headers):
            b.append(f'  <text class="mono" x="{x}" y="{y + 20}">{escape(val)}</text>')
        y += 34

    b.append('  <text class="mono muted" x="28" y="362">Because h[R]=5 &gt;= lMax=4 throughout, rightMax[L] &gt;= 5 &gt;= lMax; leftMax alone governs water[L].</text>')
    write_pair(
        "ch03_trapping_rain_water_trace",
        H,
        "Trapping Rain Water: Two-Pointer Bottleneck State Progression",
        "Step-by-step invariant verification showing why the shorter side commits immediately",
        b,
    )


def gen_zero_array_diff_prefix():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Input nums = [1, 0, 1], queries = [[0, 2]]  -&gt;  Difference Array to Prefix Coverage</text>')
    stages = [
        ("1. Init diff[0..3]", [0, 0, 0, 0], "c-gray", 112),
        ("2. Apply [0, 2]: diff[0]+=1, diff[3]-=1", [1, 0, 0, -1], "c-amber", 178),
        ("3. Prefix sum cov[i] = sum(diff[0..i])", [1, 1, 1, 0], "c-teal", 244),
    ]
    for label, arr, cls, y in stages:
        b.append(f'  <text class="monob" x="28" y="{y + 24}">{escape(label)}</text>')
        for i, v in enumerate(arr):
            x = 408 + i * 92
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="78" height="38" rx="6"/>')
            b.append(f'  <text class="monob" x="{x + 39}" y="{y + 24}" text-anchor="middle">{v}</text>')
            if y == 112:
                b.append(f'  <text class="small muted" x="{x + 39}" y="{y - 6}" text-anchor="middle">idx {i}</text>')

    b.append('  <rect class="c-green" x="28" y="304" width="744" height="54" rx="9"/>')
    b.append('  <text class="monob t-green" x="44" y="327">Verification: nums[i] &lt;= cov[i] for all i in 0..n-1  (1&lt;=1, 0&lt;=1, 1&lt;=1 -&gt; true)</text>')
    b.append('  <text class="mono muted" x="44" y="346">Complexity drops from O(n * q) per-query updates to O(n + q) with sentinel slot diff[n].</text>')
    write_pair(
        "ch03_zero_array_diff_prefix",
        H,
        "Zero Array Transformation: Difference-Array Pipeline",
        "Each range query performs two O(1) endpoint edits; one prefix pass recovers per-index capacity",
        b,
    )


def gen_convex_hull_chains():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Andrew Monotone Chain: Cross-Product Orientation Test</text>')
    # Left: Lower hull schematic
    b.append('  <rect class="c-blue" x="28" y="108" width="360" height="176" rx="9"/>')
    b.append('  <text class="monob t-blue" x="44" y="132">Pass 1: Lower Hull (left to right)</text>')
    b.append('  <polyline points="68,210 150,256 260,248 340,180" fill="none" stroke="#1A5FC4" stroke-width="2.5"/>')
    pts_l = [(68, 210, "A"), (150, 256, "B"), (260, 248, "C"), (340, 180, "D")]
    for px, py, lbl in pts_l:
        b.append(f'  <circle cx="{px}" cy="{py}" r="6" class="m-blue"/>')
        b.append(f'  <text class="monob" x="{px}" y="{py - 12}" text-anchor="middle">{lbl}</text>')
    b.append('  <text class="mono muted" x="44" y="274">Pop while cross(p[-2], p[-1], cur) &lt; 0</text>')

    # Right: Upper hull schematic
    b.append('  <rect class="c-teal" x="412" y="108" width="360" height="176" rx="9"/>')
    b.append('  <text class="monob t-teal" x="428" y="132">Pass 2: Upper Hull (right to left)</text>')
    b.append('  <polyline points="724,180 644,142 534,148 452,210" fill="none" stroke="#0E7168" stroke-width="2.5"/>')
    pts_u = [(724, 180, "D"), (644, 142, "E"), (534, 148, "F"), (452, 210, "A")]
    for px, py, lbl in pts_u:
        b.append(f'  <circle cx="{px}" cy="{py}" r="6" class="m-teal"/>')
        b.append(f'  <text class="monob" x="{px}" y="{py + 22}" text-anchor="middle">{lbl}</text>')
    b.append('  <text class="mono muted" x="428" y="274">Retain collinear boundary points (cross == 0)</text>')

    b.append('  <rect class="c-purple" x="28" y="302" width="744" height="56" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="325">cross(O, A, B) = (A.x - O.x)*(B.y - O.y) - (A.y - O.y)*(B.x - O.x)</text>')
    b.append('  <text class="mono muted" x="44" y="345">Each point is pushed and popped at most twice: O(n log n) sort + O(n) stack scans.</text>')
    write_pair(
        "ch03_convex_hull_chains",
        H,
        "Convex Hull: Lower and Upper Monotone Chain Construction",
        "Lexicographic sorting reduces 2D hull construction to two linear stack sweeps",
        b,
    )


if __name__ == "__main__":
    gen_pattern_primer_elimination()
    gen_product_except_self_passes()
    gen_rotate_image_steps()
    gen_set_matrix_zeroes_lanes()
    gen_trapping_rain_water_trace()
    gen_zero_array_diff_prefix()
    gen_convex_hull_chains()
    print("Generated 7 Light + Dark SVG pairs in src/figures/ and src/figures/dark/")
