#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 10
(Hash Tables) using tools/figkit.py.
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


def gen_subarray_sum_equals_k_trace():
    H = 420
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">1. Prefix Sums on nums = [1, -1, 1, 1], k = 1 (Non-Monotonic)</text>')
    nums = [1, -1, 1, 1]
    prefixes = [0, 1, 0, 1, 2]
    x0, cw = 156, 118

    # Prefix nodes
    for idx, p in enumerate(prefixes):
        cx = x0 + idx * cw
        lbl = "empty" if idx == 0 else f"i = {idx - 1} ({nums[idx - 1]:+d})"
        cls = "c-purple" if idx == 0 else ("c-green" if p in (1, 2) else "c-teal")
        b.append(f'  <text class="small muted" x="{cx + 42}" y="114" text-anchor="middle">{lbl}</text>')
        b.append(f'  <rect class="{cls}" x="{cx}" y="122" width="84" height="36" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx + 42}" y="145" text-anchor="middle">P[{idx}] = {p}</text>')
        if idx < len(prefixes) - 1:
            b.append(arrow(cx + 84, 140, cx + cw, 140, tone="wire"))

    # Step-by-step map evolution table
    b.append('  <text class="monob t-purple" x="28" y="190">2. Frequency Map Lookup Before Insertion (prevents self-matching)</text>')
    steps = [
        ("Init", "-", "sum = 0", "seed {0: 1}", "+0 (total = 0)", "{0: 1}", "c-purple"),
        ("i = 0", "+1", "sum = 1", "need 1 - 1 = 0 -> freq[0] = 1", "+1 (total = 1)", "{0: 1, 1: 1}", "c-green"),
        ("i = 1", "-1", "sum = 0", "need 0 - 1 = -1 -> freq[-1] = 0", "+0 (total = 1)", "{0: 2, 1: 1}", "c-gray"),
        ("i = 2", "+1", "sum = 1", "need 1 - 1 = 0 -> freq[0] = 2", "+2 (total = 3)", "{0: 2, 1: 2}", "c-green"),
        ("i = 3", "+1", "sum = 2", "need 2 - 1 = 1 -> freq[1] = 2", "+2 (total = 5)", "{0: 2, 1: 2, 2: 1}", "c-teal"),
    ]
    y = 204
    for step, val, s_txt, q_txt, delta, mp, cls in steps:
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="40" y="{y + 19}">{step}</text>')
        b.append(f'  <text class="mono" x="104" y="{y + 19}">{val}</text>')
        b.append(f'  <text class="mono" x="152" y="{y + 19}">{s_txt}</text>')
        b.append(f'  <text class="small" x="242" y="{y + 19}">{escape(q_txt)}</text>')
        b.append(f'  <text class="monob t-blue" x="480" y="{y + 19}">{delta}</text>')
        b.append(f'  <text class="mono muted" x="614" y="{y + 19}">{escape(mp)}</text>')
        y += 32

    b.append('  <rect class="c-gray" x="28" y="370" width="744" height="36" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="393">At i = 2, P[3] = 1 matches both P[0] = 0 ([1,-1,1]) and P[2] = 0 ([1]); total = 5 subarrays.</text>')

    write_pair(
        "ch10_subarray_sum_equals_k_trace",
        H,
        "Subarray Sum Equals K: Prefix-Sum Frequency Map Evolution",
        "Tracing nums = [1, -1, 1, 1], k = 1 where negative values break sliding-window monotonicity",
        b,
    )


def gen_longest_consecutive_sequence_trace():
    H = 410
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">1. Input HashSet: {100, 4, 200, 1, 3, 2} (Start-Node Filter: x - 1 not in set)</text>')

    elems = [
        (100, True, "99 absent -> START"),
        (4, False, "3 present -> SKIP"),
        (200, True, "199 absent -> START"),
        (1, True, "0 absent -> START"),
        (3, False, "2 present -> SKIP"),
        (2, False, "1 present -> SKIP"),
    ]
    x0, cw = 28, 126
    for i, (val, is_start, note) in enumerate(elems):
        cx = x0 + i * cw
        cls = "c-green" if is_start else "c-gray"
        tcls = "t-green" if is_start else "muted"
        b.append(f'  <rect class="{cls}" x="{cx}" y="106" width="114" height="58" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx + 57}" y="130" text-anchor="middle">x = {val}</text>')
        b.append(f'  <text class="small {tcls}" x="{cx + 57}" y="150" text-anchor="middle">{escape(note)}</text>')

    b.append('  <text class="monob t-purple" x="28" y="196">2. Forward Chain Expansions (Only Three Chains Initiated)</text>')

    # Chain 1: 1 -> 2 -> 3 -> 4
    b.append('  <text class="monob t-green" x="28" y="232">Start x = 1:</text>')
    chain1 = [1, 2, 3, 4]
    for idx, v in enumerate(chain1):
        cx = 152 + idx * 104
        b.append(f'  <rect class="c-green" x="{cx}" y="212" width="68" height="32" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx + 34}" y="233" text-anchor="middle">{v}</text>')
        if idx < len(chain1) - 1:
            b.append(arrow(cx + 68, 228, cx + 104, 228, tone="green"))
    b.append('  <text class="small t-green" x="572" y="233">5 absent -> length = 4 (best)</text>')

    # Chain 2: 100
    b.append('  <text class="monob t-blue" x="28" y="280">Start x = 100:</text>')
    b.append('  <rect class="c-blue" x="152" y="260" width="68" height="32" rx="7"/>')
    b.append('  <text class="monob" x="186" y="281" text-anchor="middle">100</text>')
    b.append('  <text class="small muted" x="238" y="281">101 absent -> length = 1</text>')

    # Chain 3: 200
    b.append('  <text class="monob t-teal" x="28" y="328">Start x = 200:</text>')
    b.append('  <rect class="c-teal" x="152" y="308" width="68" height="32" rx="7"/>')
    b.append('  <text class="monob" x="186" y="329" text-anchor="middle">200</text>')
    b.append('  <text class="small muted" x="238" y="329">201 absent -> length = 1</text>')

    b.append('  <rect class="c-gray" x="28" y="356" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="381">Amortized O(n): each value is tested once in the outer loop and at most once in the inner while loop.</text>')

    write_pair(
        "ch10_longest_consecutive_sequence_trace",
        H,
        "Longest Consecutive Sequence: Start-Node Filtering and O(n) Chains",
        "Skipping non-starts (x - 1 in set) ensures disjoint forward walks across {100, 4, 200, 1, 3, 2}",
        b,
    )


def gen_first_missing_positive_trace():
    H = 420
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">In-Place Cyclic Placement: Value v in [1..n] Belongs at Index v - 1 (n = 4)</text>')

    stages = [
        ("Initial", [3, 4, -1, 1], {0: "c-amber", 1: "c-gray", 2: "c-red", 3: "c-gray"}, "i = 0: v = 3 -> target idx 2"),
        ("Swap (0, 2)", [-1, 4, 3, 1], {0: "c-red", 1: "c-amber", 2: "c-green", 3: "c-gray"}, "i = 0: -1 out of [1..4] -> advance i"),
        ("Swap (1, 3)", [-1, 1, 3, 4], {0: "c-red", 1: "c-amber", 2: "c-green", 3: "c-green"}, "i = 1: v = 1 -> target idx 0 (stay at i = 1)"),
        ("Swap (1, 0)", [1, -1, 3, 4], {0: "c-green", 1: "c-red", 2: "c-green", 3: "c-green"}, "i = 1: -1 out of range -> advance i = 2, 3"),
    ]

    x0, cw = 152, 86
    for idx in range(4):
        cx = x0 + idx * cw
        b.append(f'  <text class="small muted" x="{cx + 36}" y="114" text-anchor="middle">idx {idx} (want {idx + 1})</text>')

    y = 122
    for lbl, arr, colors, note in stages:
        b.append(f'  <text class="monob" x="28" y="{y + 23}">{lbl}</text>')
        for i, val in enumerate(arr):
            cx = x0 + i * cw
            b.append(f'  <rect class="{colors[i]}" x="{cx}" y="{y}" width="72" height="34" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + 36}" y="{y + 22}" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="504" y="{y + 22}">{escape(note)}</text>')
        y += 50

    # Final scan row
    b.append('  <rect class="c-blue" x="28" y="330" width="744" height="36" rx="8"/>')
    b.append('  <text class="monob t-blue" x="44" y="353">Final Scan: idx 0 has 1 (ok) -> idx 1 has -1 != 2 -> Return 2</text>')

    b.append('  <rect class="c-gray" x="28" y="374" width="744" height="34" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="396">Each swap places at least one value into its final slot; total swaps &lt;= n =&gt; O(n) time, O(1) space.</text>')

    write_pair(
        "ch10_first_missing_positive_trace",
        H,
        "First Missing Positive: Cyclic Placement Using the Array as a Hash Table",
        "Tracing nums = [3, 4, -1, 1] through index-value swaps until every valid v occupies slot v - 1",
        b,
    )


def gen_design_hash_map_trace():
    H = 420
    b = []
    # Left panel: Separate Chaining
    b.append('  <text class="monob t-blue" x="28" y="92">A. Separate Chaining (M = 5, h(k) = k mod 5)</text>')
    b.append('  <text class="small muted" x="28" y="110">Keys inserted: (1, 10), (6, 20), (11, 30), (2, 40)</text>')

    buckets = [
        ("0", []),
        ("1", ["(1,10)", "(6,20)", "(11,30)"]),
        ("2", ["(2,40)"]),
        ("3", []),
        ("4", []),
    ]
    by = 126
    for idx_str, chain in buckets:
        b.append(f'  <rect class="c-gray" x="28" y="{by}" width="44" height="34" rx="6"/>')
        b.append(f'  <text class="monob" x="50" y="{by + 22}" text-anchor="middle">[{idx_str}]</text>')
        if not chain:
            b.append(f'  <text class="small muted" x="86" y="{by + 22}">null</text>')
        else:
            cx = 98
            b.append(arrow(72, by + 17, cx, by + 17, tone="blue"))
            for j, pair in enumerate(chain):
                cls = "c-amber" if len(chain) > 1 else "c-green"
                b.append(f'  <rect class="{cls}" x="{cx}" y="{by}" width="76" height="34" rx="6"/>')
                b.append(f'  <text class="mono" x="{cx + 38}" y="{by + 22}" text-anchor="middle">{pair}</text>')
                if j < len(chain) - 1:
                    b.append(arrow(cx + 76, by + 17, cx + 96, by + 17, tone="amber"))
                cx += 96
        by += 44

    # Vertical divider
    b.append('  <line class="hair" x1="406" y1="84" x2="406" y2="346"/>')

    # Right panel: Open Addressing + Tombstones
    b.append('  <text class="monob t-purple" x="424" y="92">B. Open Addressing + Tombstone (M = 5)</text>')
    b.append('  <text class="small muted" x="424" y="110">Insert 1, 6, 11 -> remove(6) -> get(11)</text>')

    slots = [
        ("0", "EMPTY", "c-gray", "stop probe"),
        ("1", "(1, 10)", "c-blue", "h(11) = 1 (occupied)"),
        ("2", "TOMBSTONE", "c-red", "was (6, 20): skip on get"),
        ("3", "(11, 30)", "c-green", "FOUND at probe +2"),
        ("4", "EMPTY", "c-gray", ""),
    ]
    sy = 126
    for idx_str, content, cls, note in slots:
        b.append(f'  <rect class="c-gray" x="424" y="{sy}" width="44" height="34" rx="6"/>')
        b.append(f'  <text class="monob" x="446" y="{sy + 22}" text-anchor="middle">[{idx_str}]</text>')
        b.append(f'  <rect class="{cls}" x="476" y="{sy}" width="118" height="34" rx="6"/>')
        b.append(f'  <text class="monob" x="535" y="{sy + 22}" text-anchor="middle">{content}</text>')
        if note:
            b.append(f'  <text class="small muted" x="606" y="{sy + 22}">{escape(note)}</text>')
        sy += 44

    # Bottom takeaway
    b.append('  <rect class="c-gray" x="28" y="356" width="744" height="48" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="378">Clearing slot [2] to EMPTY instead of TOMBSTONE breaks linear probing and makes (11, 30) unreachable.</text>')
    b.append('  <text class="mono muted" x="44" y="396">Resizing when load factor alpha = n / M exceeds 0.75 keeps expected probe/chain length O(1).</text>')

    write_pair(
        "ch10_design_hash_map_trace",
        H,
        "Hash Table Collision Resolution: Separate Chaining vs. Open Addressing",
        "Comparing bucket lists against linear probing and tombstone markers when keys 1, 6, and 11 collide",
        b,
    )


def gen_subarray_sums_divisible_by_k_trace():
    H = 420
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">1. Negative-Safe Modular Normalization: rem = ((sum % k) + k) % k  (k = 5)</text>')

    # Two-box comparison of raw % vs normalized %
    b.append('  <rect class="c-red" x="28" y="106" width="356" height="62" rx="8"/>')
    b.append('  <text class="monob t-red" x="44" y="130">Raw Signed Remainder (Bug in Java/C++/Kotlin)</text>')
    b.append('  <text class="mono" x="44" y="152">-2 % 5 = -2   !=   3 % 5 = 3  (splits class!)</text>')

    b.append('  <rect class="c-green" x="416" y="106" width="356" height="62" rx="8"/>')
    b.append('  <text class="monob t-green" x="432" y="130">Canonical Remainder in [0, k - 1]</text>')
    b.append('  <text class="mono" x="432" y="152">((-2 % 5) + 5) % 5 = 3  ==  3 % 5 = 3</text>')

    b.append('  <text class="monob t-purple" x="28" y="200">2. Trace on nums = [4, 5, 0, -2, -3, 1], k = 5 (remFreq starts with {0: 1})</text>')

    rows = [
        ("i = 0 (4)", "sum = 4", "rem = 4", "+0 -> ans = 0", "{0:1, 4:1}", "c-gray"),
        ("i = 1 (5)", "sum = 9", "rem = 4", "+1 -> ans = 1", "{0:1, 4:2}", "c-green"),
        ("i = 2 (0)", "sum = 9", "rem = 4", "+2 -> ans = 3", "{0:1, 4:3}", "c-green"),
        ("i = 3 (-2)", "sum = 7", "rem = 2", "+0 -> ans = 3", "{0:1, 4:3, 2:1}", "c-gray"),
        ("i = 4 (-3)", "sum = 4", "rem = 4", "+3 -> ans = 6", "{0:1, 4:4, 2:1}", "c-teal"),
        ("i = 5 (1)", "sum = 5", "rem = 0", "+1 -> ans = 7", "{0:2, 4:4, 2:1}", "c-blue"),
    ]
    y = 212
    for step, s_txt, r_txt, delta, mp, cls in rows:
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="25" rx="5"/>')
        b.append(f'  <text class="monob" x="40" y="{y + 17}">{step}</text>')
        b.append(f'  <text class="mono" x="150" y="{y + 17}">{s_txt}</text>')
        b.append(f'  <text class="monob t-purple" x="252" y="{y + 17}">{r_txt}</text>')
        b.append(f'  <text class="monob t-blue" x="356" y="{y + 17}">{delta}</text>')
        b.append(f'  <text class="mono muted" x="516" y="{y + 17}">{escape(mp)}</text>')
        y += 28

    b.append('  <rect class="c-gray" x="28" y="382" width="744" height="28" rx="6"/>')
    b.append('  <text class="mono muted" x="44" y="401">Congruence invariant: (P[j] - P[i]) mod k == 0  &lt;=&gt;  P[j] mod k == P[i] mod k; total = C(4,2) + C(2,2) = 7.</text>')

    write_pair(
        "ch10_subarray_sums_divisible_by_k_trace",
        H,
        "Subarray Sums Divisible By K: Canonical Remainders and Congruence Classes",
        "Normalizing negative remainders into [0, k - 1] and counting matching prefix classes for k = 5",
        b,
    )


def main():
    gen_subarray_sum_equals_k_trace()
    gen_longest_consecutive_sequence_trace()
    gen_first_missing_positive_trace()
    gen_design_hash_map_trace()
    gen_subarray_sums_divisible_by_k_trace()
    print("Generated 5 secondary Light + Dark SVG pairs for Chapter 10.")


if __name__ == "__main__":
    main()
