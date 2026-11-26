#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 16
(Bit Manipulation) using tools/figkit.py.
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


def gen_single_number_iii_trace():
    H = 440
    b = []

    # Stage 1: Pass 1 XOR + Lowbit extraction
    b.append('  <text class="monob t-blue" x="28" y="92">1. Pass 1: Global XOR and Two\'s-Complement Lowbit Extraction</text>')
    b.append('  <rect class="c-blue" x="28" y="104" width="356" height="106" rx="10"/>')
    b.append('  <text class="small muted" x="44" y="126">Input: nums = [1, 2, 1, 3, 2, 5]</text>')
    b.append('  <text class="monob" x="44" y="150">xorSum = 1^2^1^3^2^5 = 3 ^ 5</text>')
    b.append('  <text class="monob t-blue" x="44" y="174">3 = 011_2,  5 = 101_2  -&gt;  xorSum = 110_2 (6)</text>')
    b.append('  <text class="small muted" x="44" y="196">Set bits in xorSum mark positions where 3 and 5 differ.</text>')

    b.append(arrow(384, 157, 414, 157, "purple"))

    b.append('  <rect class="c-purple" x="416" y="104" width="356" height="106" rx="10"/>')
    b.append('  <text class="monob t-purple" x="432" y="126">lowbit = xorSum &amp; (-xorSum)</text>')
    b.append('  <text class="mono" x="432" y="150"> xorSum = ...0000 0110  ( 6)</text>')
    b.append('  <text class="mono" x="432" y="170">-xorSum = ...1111 1010  (-6)</text>')
    b.append('  <text class="monob t-purple" x="432" y="194">    AND = ...0000 0010  (bit 1 = 2)</text>')

    # Stage 2: Pass 2 Disjoint Partition
    b.append('  <text class="monob t-teal" x="28" y="240">2. Pass 2: Partition by Bit 1 (lowbit = 010_2)</text>')

    # Bucket A: bit 1 set
    b.append('  <rect class="c-green" x="28" y="254" width="356" height="104" rx="10"/>')
    b.append('  <text class="monob t-green" x="44" y="276">Bucket A: (num &amp; 010_2) != 0</text>')
    items_a = [("2", "010", "c-gray"), ("3", "011", "m-green"), ("2", "010", "c-gray")]
    for idx, (val, bits, cls) in enumerate(items_a):
        cx = 44 + idx * 82
        b.append(f'  <rect class="{cls}" x="{cx}" y="288" width="72" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx+36}" y="305" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="{cx+36}" y="319" text-anchor="middle">{bits}</text>')
    b.append('  <text class="monob t-green" x="44" y="346">XOR = 2 ^ 3 ^ 2 = 3  (pair 2 cancels)</text>')

    # Bucket B: bit 1 clear
    b.append('  <rect class="c-amber" x="416" y="254" width="356" height="104" rx="10"/>')
    b.append('  <text class="monob t-amber" x="432" y="276">Bucket B: (num &amp; 010_2) == 0</text>')
    items_b = [("1", "001", "c-gray"), ("1", "001", "c-gray"), ("5", "101", "m-amber")]
    for idx, (val, bits, cls) in enumerate(items_b):
        cx = 432 + idx * 82
        b.append(f'  <rect class="{cls}" x="{cx}" y="288" width="72" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx+36}" y="305" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="{cx+36}" y="319" text-anchor="middle">{bits}</text>')
    b.append('  <text class="monob t-amber" x="432" y="346">XOR = 1 ^ 1 ^ 5 = 5  (pair 1 cancels)</text>')

    # Invariant footer
    b.append('  <rect class="c-gray" x="28" y="374" width="744" height="46" rx="10"/>')
    b.append('  <text class="small" x="44" y="395">Partition Invariant: Identical pairs share bit 1 and land in the same bucket; distinct singletons differ at bit 1 and split.</text>')
    b.append('  <text class="monob t-blue" x="44" y="412">Result: [3, 5]   |   Time: O(n) (two linear passes)   |   Auxiliary Space: O(1)</text>')

    write_pair(
        "ch16_single_number_iii_trace",
        H,
        "Single Number III: Lowbit Extraction and Disjoint Bucket Partition",
        "Isolating a distinguishing bit via xorSum & (-xorSum) reduces two singletons to two independent XOR scans",
        b,
    )


def gen_max_xor_trace():
    H = 450
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Binary Trie (5-bit prefixes) for nums = [3, 10, 5, 25, 2, 8]  |  Query: num = 5 (00101_2)</text>')

    # Trie coordinates (compact, clean hierarchy)
    # Levels: root (y=118), b4 (y=168), b3 (y=218), b2 (y=268), b1 (y=318), b0 (y=368)
    nodes = {
        "r":     (280, 122, "root", "c-gray"),
        "0":     (160, 174, "0", "c-gray"),
        "1":     (410, 174, "1", "m-green"),
        "00":    (100, 226, "0", "c-gray"),
        "01":    (220, 226, "1", "c-gray"),
        "11":    (410, 226, "1", "m-green"),
        "000":   (68,  278, "0", "c-gray"),
        "001":   (140, 278, "1", "c-gray"),
        "010":   (220, 278, "0", "c-gray"),
        "110":   (410, 278, "0", "m-green"),
        "0001":  (68,  330, "1", "c-gray"),
        "0010":  (140, 330, "0", "c-gray"),
        "0100":  (192, 330, "0", "c-gray"),
        "0101":  (248, 330, "1", "c-gray"),
        "1100":  (410, 330, "0", "m-amber"),
        "2":     (44,  380, "2", "c-gray"),
        "3":     (92,  380, "3", "c-gray"),
        "5":     (140, 380, "5", "c-blue"),
        "8":     (192, 380, "8", "c-gray"),
        "10":    (248, 380, "10", "c-gray"),
        "25":    (410, 380, "25", "m-green"),
    }
    edges = [
        ("r", "0", "wire"), ("r", "1", "green"),
        ("0", "00", "wire"), ("0", "01", "wire"), ("1", "11", "green"),
        ("00", "000", "wire"), ("00", "001", "wire"), ("01", "010", "wire"), ("11", "110", "green"),
        ("000", "0001", "wire"), ("001", "0010", "wire"), ("010", "0100", "wire"), ("010", "0101", "wire"), ("110", "1100", "amber"),
        ("0001", "2", "wire"), ("0001", "3", "wire"), ("0010", "5", "wire"), ("0100", "8", "wire"), ("0101", "10", "wire"), ("1100", "25", "amber"),
    ]

    for u, v, tone in edges:
        x1, y1, _, _ = nodes[u]
        x2, y2, _, _ = nodes[v]
        b.append(arrow(x1, y1 + 14, x2, y2 - 14, tone))

    for key, (x, y, lbl, cls) in nodes.items():
        w = 46 if key == "r" else 34
        b.append(f'  <rect class="{cls}" x="{x - w/2:.0f}" y="{y - 14}" width="{w}" height="28" rx="8"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y + 5}" text-anchor="middle">{lbl}</text>')

    # Right panel: bit-by-bit greedy decision table for num = 5 (00101)
    b.append('  <rect class="c-blue" x="466" y="106" width="306" height="286" rx="10"/>')
    b.append('  <text class="monob t-blue" x="482" y="130">Greedy Query: num = 5 (00101)</text>')
    steps = [
        ("Bit 4 (16)", "bit=0, want 1", "HIT  -> +16", "t-green"),
        ("Bit 3 ( 8)", "bit=0, want 1", "HIT  -> +8",  "t-green"),
        ("Bit 2 ( 4)", "bit=1, want 0", "HIT  -> +4",  "t-green"),
        ("Bit 1 ( 2)", "bit=0, want 1", "MISS -> +0",  "t-amber"),
        ("Bit 0 ( 1)", "bit=1, want 0", "MISS -> +0",  "t-amber"),
    ]
    for idx, (bit_lbl, want, res, tone) in enumerate(steps):
        sy = 158 + idx * 40
        b.append(f'  <rect class="card" x="480" y="{sy - 16}" width="278" height="32" rx="6"/>')
        b.append(f'  <text class="mono" x="490" y="{sy + 4}">{bit_lbl}</text>')
        b.append(f'  <text class="small muted" x="572" y="{sy + 4}">{want}</text>')
        b.append(f'  <text class="monob {tone}" x="668" y="{sy + 4}">{res}</text>')

    b.append('  <text class="monob t-green" x="482" y="368">Partner = 25 (11001)</text>')
    b.append('  <text class="monob t-blue" x="482" y="384">5 XOR 25 = 11100_2 = 28</text>')

    # Bottom dominance note
    b.append('  <rect class="c-gray" x="28" y="404" width="744" height="32" rx="8"/>')
    b.append('  <text class="small" x="44" y="425">Exchange Argument: 2^i &gt; (2^i - 1) = sum_{j &lt; i} 2^j, so taking an available opposite child at bit i is unconditionally optimal.</text>')

    write_pair(
        "ch16_maximum_xor_of_two_numbers_trace",
        H,
        "Maximum XOR Of Two Numbers: Binary Trie Greedy Query Trace",
        "Traversing from MSB to LSB selects the opposite child whenever present to maximize XOR bit by bit",
        b,
    )


def gen_pow_x_n_trace():
    H = 420
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Iterative Binary Exponentiation: x = 2.0, n = 10 = 1010_2 = 2^3 + 2^1</text>')

    cols = [
        ("Bit k", 28, 70),
        ("exp (bin)", 104, 114),
        ("exp % 2", 224, 86),
        ("base = x^(2^k)", 316, 140),
        ("Action on result", 462, 198),
        ("result", 666, 106),
    ]
    for title, x, w in cols:
        b.append(f'  <rect class="c-gray" x="{x}" y="106" width="{w}" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="126" text-anchor="middle">{title}</text>')

    rows = [
        ("k = 0", "10 (1010)", "0 (even)", "2.0  (2^1)", "skip multiply; square base", "1.0", "c-gray"),
        ("k = 1", " 5 ( 101)", "1 (odd)",  "4.0  (2^2)", "result *= 4.0; square base", "4.0", "c-green"),
        ("k = 2", " 2 (  10)", "0 (even)", "16.0 (2^4)", "skip multiply; square base", "4.0", "c-gray"),
        ("k = 3", " 1 (   1)", "1 (odd)",  "256.0(2^8)", "result *= 256; square base", "1024.0", "c-green"),
    ]
    for r_idx, (k, exp_s, par, base_s, act, res_s, cls) in enumerate(rows):
        ry = 144 + r_idx * 44
        vals = [k, exp_s, par, base_s, act, res_s]
        for (title, x, w), val in zip(cols, vals):
            c_cls = cls if cls != "c-gray" else "card"
            b.append(f'  <rect class="{c_cls}" x="{x}" y="{ry}" width="{w}" height="36" rx="6"/>')
            b.append(f'  <text class="mono" x="{x + w/2:.0f}" y="{ry + 22}" text-anchor="middle">{val}</text>')

    # Lower panel: Invariant & Int.MIN_VALUE warning
    b.append('  <rect class="c-purple" x="28" y="328" width="364" height="72" rx="10"/>')
    b.append('  <text class="monob t-purple" x="44" y="350">Loop Invariant</text>')
    b.append('  <text class="small" x="44" y="370">At every step: result * base^exp = x^n</text>')
    b.append('  <text class="small muted" x="44" y="388">When exp reaches 0, base^0 = 1, so result = x^n.</text>')

    b.append('  <rect class="c-red" x="408" y="328" width="364" height="72" rx="10"/>')
    b.append('  <text class="monob t-red" x="424" y="350">32-Bit Negation Overflow Trap</text>')
    b.append('  <text class="small" x="424" y="370">n = -2^31 (Int.MIN_VALUE): -n overflows 32-bit Int.</text>')
    b.append('  <text class="monob t-red" x="424" y="388">Fix: widen n to 64-bit i64/Long before negating.</text>')

    write_pair(
        "ch16_pow_x_n_trace",
        H,
        "Pow(x, n): Bit-Driven Exponentiation by Squaring Trace",
        "Each set bit k of the exponent multiplies the running product by x^(2^k) in O(log |n|) steps",
        b,
    )


def gen_divide_two_integers_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Binary Long Division via Doubling Multiples: dividend = 43, divisor = 3</text>')

    rounds = [
        ("Round 1", "rem = 43", "3 -> 6 -> 12 -> 24  (48 > 43 stop)", "sub 24 (3 * 8)", "rem = 19, q += 8  (1000_2)", "c-blue"),
        ("Round 2", "rem = 19", "3 -> 6 -> 12        (24 > 19 stop)", "sub 12 (3 * 4)", "rem =  7, q += 4  (1100_2)", "c-teal"),
        ("Round 3", "rem =  7", "3 -> 6              (12 >  7 stop)", "sub  6 (3 * 2)", "rem =  1, q += 2  (1110_2)", "c-green"),
    ]
    for idx, (rnd, rem0, dbl, sub, upd, cls) in enumerate(rounds):
        ry = 108 + idx * 72
        b.append(f'  <rect class="{cls}" x="28" y="{ry}" width="744" height="60" rx="10"/>')
        b.append(f'  <text class="monob" x="44" y="{ry + 24}">{rnd} ({rem0})</text>')
        b.append(f'  <text class="mono" x="196" y="{ry + 24}">Doubling: {escape(dbl)}</text>')
        b.append(f'  <text class="small muted" x="44" y="{ry + 46}">Action: {sub}</text>')
        b.append(f'  <text class="monob" x="240" y="{ry + 46}">{upd}</text>')

    # Final decomposition bar
    b.append('  <rect class="c-amber" x="28" y="328" width="744" height="44" rx="8"/>')
    b.append('  <text class="monob t-amber" x="44" y="355">Stop (rem = 1 &lt; 3):  43 = 3*(8 + 4 + 2) + 1  =&gt;  quotient = 14 (1110_2), remainder = 1</text>')

    # Overflow guard
    b.append('  <rect class="c-red" x="28" y="382" width="744" height="42" rx="8"/>')
    b.append('  <text class="small" x="44" y="408">Overflow Guard: (-2^31) / (-1) = +2^31 exceeds 32-bit signed max (2^31 - 1); clamp to INT_MAX and widen to 64-bit before abs().</text>')

    write_pair(
        "ch16_divide_two_integers_trace",
        H,
        "Divide Two Integers: Doubling-Multiples Binary Long Division",
        "Each outer round strips the largest power-of-two multiple divisor * 2^k fitting inside the remainder",
        b,
    )


def gen_longest_nice_subarray_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Sliding Disjoint Bitmask Window on nums = [1, 3, 8, 48, 10]  (6-bit view)</text>')

    rows = [
        ("r=0", "1  (000001)", "000000 & 000001 = 0", "OR 1  -> mask=000001", "[1]",       "len=1", "c-blue"),
        ("r=1", "3  (000011)", "000001 & 000011 != 0", "XOR 1 -> left=1; OR 3", "[3]",       "len=1", "c-amber"),
        ("r=2", "8  (001000)", "000011 & 001000 = 0", "OR 8  -> mask=001011", "[3,8]",     "len=2", "c-teal"),
        ("r=3", "48 (110000)", "001011 & 110000 = 0", "OR 48 -> mask=111011", "[3,8,48]",  "len=3*", "c-green"),
        ("r=4", "10 (001010)", "111011 & 001010 != 0", "XOR 3, XOR 8 -> left=3", "[48,10]",  "len=2", "c-red"),
    ]

    headers = [("Step", 28, 56), ("nums[r]", 90, 114), ("Collision Test", 210, 174), ("Mask Transition", 390, 198), ("Window", 594, 102), ("Len", 702, 70)]
    for title, x, w in headers:
        b.append(f'  <rect class="c-gray" x="{x}" y="106" width="{w}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="125" text-anchor="middle">{title}</text>')

    for idx, (st, num_s, test_s, trans_s, win_s, len_s, cls) in enumerate(rows):
        ry = 142 + idx * 44
        vals = [st, num_s, test_s, trans_s, win_s, len_s]
        for (_, x, w), val in zip(headers, vals):
            b.append(f'  <rect class="{cls}" x="{x}" y="{ry}" width="{w}" height="36" rx="6"/>')
            b.append(f'  <text class="mono" x="{x + w/2:.0f}" y="{ry + 22}" text-anchor="middle">{escape(val)}</text>')

    b.append('  <rect class="c-purple" x="28" y="370" width="744" height="52" rx="10"/>')
    b.append('  <text class="monob t-purple" x="44" y="392">Why XOR Eviction Is Exact (Disjoint-Bit Invariant)</text>')
    b.append('  <text class="small" x="44" y="412">Because no two elements in [left, right-1] share a set bit, mask ^= nums[left] clears only nums[left]\'s bits in O(1).</text>')

    write_pair(
        "ch16_longest_nice_subarray_trace",
        H,
        "Longest Nice Subarray: Bitmask Collision and XOR Eviction Trace",
        "Tracking occupied bit positions in one integer allows O(1) collision checks and exact left-boundary eviction",
        b,
    )


def main():
    gen_single_number_iii_trace()
    gen_max_xor_trace()
    gen_pow_x_n_trace()
    gen_divide_two_integers_trace()
    gen_longest_nice_subarray_trace()
    print("Generated 5 Light + Dark secondary SVG pairs for Chapter 16.")


if __name__ == "__main__":
    main()
