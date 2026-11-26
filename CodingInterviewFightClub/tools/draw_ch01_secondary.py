#!/usr/bin/env python3
"""Generate 6 bespoke second-stage Light + Dark SVGs for Chapter 1 (Binary Search)
flagship pages so each has both an invariant/domain diagram AND a concrete
step-by-step visual trace diagram.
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


def gen_capacity_trace():
    H = 390
    b = []
    # Top: Capacity 14 (6 days -> fails D=5)
    b.append('  <text class="monob t-red" x="28" y="92">Test Capacity = 14 (Fails: requires 6 days &gt; budget D = 5)</text>')
    d14 = [("Day 1", "1+2+3+4=10"), ("Day 2", "5+6=11"), ("Day 3", "7=7"), ("Day 4", "8=8"), ("Day 5", "9=9"), ("Day 6!", "10=10")]
    for i, (day, load) in enumerate(d14):
        x = 28 + i * 124
        cls = "m-red" if i == 5 else "c-red"
        b.append(f'  <rect class="{cls}" x="{x}" y="104" width="116" height="58" rx="7"/>')
        b.append(f'  <text class="monob t-red" x="{x+58}" y="126" text-anchor="middle">{day}</text>')
        b.append(f'  <text class="small" x="{x+58}" y="148" text-anchor="middle">{load}</text>')

    # Middle: Capacity 15 (5 days -> optimal fit)
    b.append('  <text class="monob t-teal" x="28" y="198">Test Capacity = 15 (Feasible: packs all 10 packages in exactly 5 days)</text>')
    d15 = [("Day 1", "1+2+3+4+5=15"), ("Day 2", "6+7=13"), ("Day 3", "8=8"), ("Day 4", "9=9"), ("Day 5", "10=10")]
    for i, (day, load) in enumerate(d15):
        x = 28 + i * 149
        b.append(f'  <rect class="c-teal" x="{x}" y="210" width="140" height="58" rx="7"/>')
        b.append(f'  <text class="monob t-teal" x="{x+70}" y="232" text-anchor="middle">{day}</text>')
        b.append(f'  <text class="small" x="{x+70}" y="254" text-anchor="middle">{load}</text>')

    # Bottom: Search interval contraction
    b.append('  <rect class="c-blue" x="28" y="294" width="744" height="74" rx="9"/>')
    b.append('  <text class="monob t-blue" x="46" y="318">Binary Search Bounds: left = max(weights) = 10,  right = sum(weights) = 55</text>')
    b.append('  <text class="mono" x="46" y="340">[10,55] -&gt; mid=32 (2d OK) -&gt; [10,32] -&gt; mid=21 (3d OK) -&gt; [10,21] -&gt; mid=15 (5d OK) -&gt; mid=12,14 (NO) -&gt; 15</text>')
    b.append('  <text class="small muted" x="46" y="358">Greedy left-to-right packing is exact for fixed capacity C; outer binary search runs O(log sum(weights)) times.</text>')
    write_pair("ch01_capacity_to_ship_packages_trace", H, "Capacity to Ship Packages: Day-by-Day Cargo Packing Trace",
               "weights = [1,2,3,4,5,6,7,8,9,10], days = 5  |  Capacity 14 needs 6 days (fail); Capacity 15 fits in 5 days", b)


def gen_koko_trace():
    H = 340
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Interval Contraction Steps on piles = [3, 6, 7, 11], h = 8</text>')
    rows = [
        ("Iter 1", "[1 .. 11]", "mid = 6", "1+1+2+2 = 6h <= 8", "right = 6", "c-teal"),
        ("Iter 2", "[1 .. 6]",  "mid = 3", "1+2+3+4 = 10h > 8", "left = 4",  "c-red"),
        ("Iter 3", "[4 .. 6]",  "mid = 5", "1+2+2+3 = 8h <= 8", "right = 5", "c-teal"),
        ("Iter 4", "[4 .. 5]",  "mid = 4", "1+2+2+3 = 8h <= 8", "right = 4 -> Done", "m-teal"),
    ]
    y = 108
    for it, rng, mid, hrs, act, cls in rows:
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="44" rx="7"/>')
        b.append(f'  <text class="monob" x="44" y="{y+27}">{it}</text>')
        b.append(f'  <text class="mono" x="128" y="{y+27}">{rng}</text>')
        b.append(f'  <text class="monob" x="256" y="{y+27}">{mid}</text>')
        b.append(f'  <text class="mono" x="372" y="{y+27}">{escape(hrs)}</text>')
        b.append(f'  <text class="monob" x="590" y="{y+27}">{escape(act)}</text>')
        y += 54
    write_pair("ch01_koko_eating_bananas_trace", H, "Koko Eating Bananas: Bisection Trace",
               "Half of the speed domain is discarded on every feasibility check until left == right == 4", b)


def gen_rotated_search_trace():
    H = 350
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Finding target = 0 in nums = [4, 5, 6, 7, 0, 1, 2]: Identify Which Half Is Sorted</text>')
    rows = [
        ("Step 1", "L=0(4), mid=3(7), R=6(2)", "Left [4..7] sorted; 0 not in [4,7]", "L = mid + 1 = 4", "c-blue"),
        ("Step 2", "L=4(0), mid=5(1), R=6(2)", "Left [0..1] sorted; 0 in [0,1]",     "R = mid - 1 = 4", "c-purple"),
        ("Step 3", "L=4(0), mid=4(0), R=4(0)", "nums[mid] == target (0)",            "Return index 4",  "m-teal"),
    ]
    y = 112
    for st, state, rule, act, cls in rows:
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="58" rx="8"/>')
        b.append(f'  <text class="monob" x="44" y="{y+24}">{st}: {state}</text>')
        b.append(f'  <text class="mono muted" x="44" y="{y+46}">{rule}  -&gt;  {act}</text>')
        y += 72
    write_pair("ch01_search_in_rotated_sorted_array_trace", H, "Search in Rotated Sorted Array: Sorted-Half Elimination Trace",
               "At every midpoint, at least one half is strictly sorted, allowing O(1) range membership checks", b)


def gen_split_array_trace():
    H = 360
    b = []
    b.append('  <text class="monob t-red" x="28" y="92">Limit = 17 (Fails: requires 3 subarrays &gt; k = 2)</text>')
    for i, (lbl, s) in enumerate([("Sub 1", "[7, 2, 5] = 14"), ("Sub 2", "[10] = 10"), ("Sub 3!", "[8] = 8")]):
        x = 28 + i * 252
        b.append(f'  <rect class="c-red" x="{x}" y="106" width="240" height="52" rx="7"/>')
        b.append(f'  <text class="monob t-red" x="{x+120}" y="128" text-anchor="middle">{lbl}</text>')
        b.append(f'  <text class="mono" x="{x+120}" y="148" text-anchor="middle">{s}</text>')
    b.append('  <text class="monob t-teal" x="28" y="196">Limit = 18 (Optimal: fits in exactly k = 2 subarrays)</text>')
    for i, (lbl, s) in enumerate([("Sub 1", "[7, 2, 5] = 14"), ("Sub 2", "[10, 8] = 18")]):
        x = 28 + i * 378
        b.append(f'  <rect class="c-teal" x="{x}" y="210" width="366" height="52" rx="7"/>')
        b.append(f'  <text class="monob t-teal" x="{x+183}" y="232" text-anchor="middle">{lbl}</text>')
        b.append(f'  <text class="mono" x="{x+183}" y="252" text-anchor="middle">{s}</text>')
    b.append('  <rect class="c-purple" x="28" y="286" width="744" height="52" rx="8"/>')
    b.append('  <text class="mono" x="46" y="317">Identical structure to Capacity to Ship Packages: search [max(nums)=10, sum(nums)=32] in O(n log S).</text>')
    write_pair("ch01_split_array_largest_sum_trace", H, "Split Array Largest Sum: Greedy Subarray Partition Trace",
               "nums = [7, 2, 5, 10, 8], k = 2  |  Cap 17 needs 3 subarrays; Cap 18 fits in 2 subarrays", b)


def main():
    gen_capacity_trace()
    gen_koko_trace()
    gen_rotated_search_trace()
    gen_split_array_trace()
    print("Generated 4 bespoke second-stage Light + Dark SVGs for Chapter 1.")


if __name__ == "__main__":
    main()
