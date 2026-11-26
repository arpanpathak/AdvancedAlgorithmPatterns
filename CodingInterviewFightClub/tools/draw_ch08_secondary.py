#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 08
(Stacks and Queues) using tools/figkit.py.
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


def gen_largest_rectangle_trace():
    H = 420
    b = []

    # Left panel: Histogram bars for [2, 1, 5, 6, 2, 3] + sentinel 0
    b.append('  <text class="monob t-blue" x="28" y="92">Histogram Bars &amp; Maximal Span at Pop of Index 2 (h = 5)</text>')
    heights = [2, 1, 5, 6, 2, 3, 0]
    labels = ["0", "1", "2", "3", "4", "5", "6 (s)"]
    base_y = 258
    scale = 22
    bar_w = 46
    gap = 8
    start_x = 34

    # Shaded maximal rectangle covering indices 2 and 3 at height 5
    rx = start_x + 2 * (bar_w + gap) - 3
    rw = 2 * bar_w + gap + 6
    rh = 5 * scale
    b.append(f'  <rect class="c-green" x="{rx}" y="{base_y - rh}" width="{rw}" height="{rh}" rx="6" opacity="0.65"/>')

    for i, h in enumerate(heights):
        x = start_x + i * (bar_w + gap)
        bh = max(h * scale, 4)
        y = base_y - bh
        if i in (2, 3):
            cls = "m-blue"
        elif i == 1:
            cls = "m-amber"
        elif i == 4:
            cls = "m-red"
        elif i == 6:
            cls = "c-gray"
        else:
            cls = "c-gray"
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{bar_w}" height="{bh}" rx="5"/>')
        b.append(f'  <text class="monob" x="{x + bar_w/2:.0f}" y="{y - 6}" text-anchor="middle">{h}</text>')
        b.append(f'  <text class="small muted" x="{x + bar_w/2:.0f}" y="{base_y + 18}" text-anchor="middle">{labels[i]}</text>')

    # Left and right boundary callouts
    x_left = start_x + 1 * (bar_w + gap) + bar_w / 2
    x_right = start_x + 4 * (bar_w + gap) + bar_w / 2
    b.append(f'  <text class="small t-amber" x="{x_left:.0f}" y="{base_y + 36}" text-anchor="middle">L = 1</text>')
    b.append(f'  <text class="small t-red" x="{x_right:.0f}" y="{base_y + 36}" text-anchor="middle">R = 4</text>')
    b.append(f'  <text class="monob t-green" x="{rx + rw/2:.0f}" y="{base_y - rh - 18}" text-anchor="middle">Area = 5 x (4 - 1 - 1) = 10</text>')

    # Right panel: Stack snapshots at i = 3, i = 4 (pops 3 then 2), i = 6 (sentinel)
    px = 446
    b.append(f'  <text class="monob t-purple" x="{px}" y="92">Monotonic Increasing Stack Snapshots</text>')
    stages = [
        ("i = 3 (h=6)", "[1, 2, 3]", "heights [1, 5, 6], push 3", "c-blue", "t-blue"),
        ("i = 4 (h=2)", "pop 3 -> 6x1=6", "pop 2 -> 5x2=10 (max)", "c-green", "t-green"),
        ("i = 4 after", "[1, 4]", "heights [1, 2], push 4", "c-amber", "t-amber"),
        ("i = 6 (h=0)", "pop 5, 4, 1", "areas: 3x1, 2x4=8, 1x6=6", "c-purple", "t-purple"),
    ]
    for idx, (step, stk, detail, cls, tcls) in enumerate(stages):
        sy = 106 + idx * 46
        b.append(f'  <rect class="{cls}" x="{px}" y="{sy}" width="326" height="38" rx="8"/>')
        b.append(f'  <text class="monob {tcls}" x="{px + 10}" y="{sy + 16}">{escape(step)}</text>')
        b.append(f'  <text class="monob" x="{px + 126}" y="{sy + 16}">{escape(stk)}</text>')
        b.append(f'  <text class="small muted" x="{px + 10}" y="{sy + 32}">{escape(detail)}</text>')

    # Bottom invariant panel
    b.append('  <rect class="c-gray" x="28" y="314" width="744" height="84" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="338">Boundary Resolution Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="360">When bar i pops top p: R = i is the first strictly shorter bar to the right; L = new stack.top</text>')
    b.append('  <text class="mono muted" x="46" y="382">is the first shorter bar to the left (or -1 if empty). Width = R - L - 1; sentinel 0 flushes all.</text>')

    write_pair(
        "ch08_largest_rectangle_in_histogram_trace",
        H,
        "Largest Rectangle in Histogram: Pop-Time Boundary Resolution",
        "Tracing heights = [2, 1, 5, 6, 2, 3] with trailing sentinel 0 to resolve maximal spans",
        b,
    )


def gen_daily_temperatures_trace():
    H = 400
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Input Temperatures T[0..7] and Resolved Wait Distances</text>')
    temps = [73, 74, 75, 71, 69, 72, 76, 73]
    ans = [1, 1, 4, 2, 1, 1, 0, 0]
    cw, ch = 82, 40
    gap = 12
    sx = 32
    y_top = 108

    for i, (t, a) in enumerate(zip(temps, ans)):
        x = sx + i * (cw + gap)
        cls = "c-green" if i == 6 else ("c-amber" if i in (2, 3, 4, 5) else "c-blue")
        b.append(f'  <rect class="{cls}" x="{x}" y="{y_top}" width="{cw}" height="{ch}" rx="7"/>')
        b.append(f'  <text class="monob" x="{x + cw/2:.0f}" y="{y_top + 18}" text-anchor="middle">{t}</text>')
        b.append(f'  <text class="small muted" x="{x + cw/2:.0f}" y="{y_top + 33}" text-anchor="middle">i={i} -&gt; +{a}</text>')

    # Resolution arcs above/below
    # i=4 (69) -> i=5 (72), i=3 (71) -> i=5 (72), i=5 (72) -> i=6 (76), i=2 (75) -> i=6 (76)
    def cx(idx):
        return sx + idx * (cw + gap) + cw / 2

    b.append(arrow(cx(4), y_top + ch + 18, cx(5), y_top + ch + 4, tone="teal"))
    b.append(arrow(cx(3), y_top + ch + 30, cx(5) - 10, y_top + ch + 4, tone="amber"))
    b.append(arrow(cx(2), y_top + ch + 42, cx(6), y_top + ch + 4, tone="green"))
    b.append(f'  <text class="small t-green" x="{(cx(2)+cx(6))/2:.0f}" y="{y_top + ch + 54}" text-anchor="middle">i = 6 (76) pops i = 5 (72) and i = 2 (75)</text>')

    # Four stack state cards
    cards = [
        ("After i = 4 (69)", "Stack: [2(75), 3(71), 4(69)]", "Strictly decreasing wait list", "c-blue", "t-blue"),
        ("At i = 5 (72)", "Pop 4 (+1), Pop 3 (+2)", "Push 5 -> [2(75), 5(72)]", "c-amber", "t-amber"),
        ("At i = 6 (76)", "Pop 5 (+1), Pop 2 (+4)", "Push 6 -> [6(76)]", "c-green", "t-green"),
        ("End i = 7 (73)", "Stack: [6(76), 7(73)]", "Unresolved entries stay 0", "c-purple", "t-purple"),
    ]
    cw2 = 176
    for k, (hdr, l1, l2, cls, tcls) in enumerate(cards):
        x = 28 + k * (cw2 + 13)
        y = 216
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{cw2}" height="74" rx="9"/>')
        b.append(f'  <text class="monob {tcls}" x="{x + 10}" y="{y + 20}">{escape(hdr)}</text>')
        b.append(f'  <text class="small" x="{x + 10}" y="{y + 42}">{escape(l1)}</text>')
        b.append(f'  <text class="small muted" x="{x + 10}" y="{y + 60}">{escape(l2)}</text>')

    # Invariant footer
    b.append('  <rect class="c-gray" x="28" y="308" width="744" height="72" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="332">Monotonic Decreasing Index-Stack Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="356">Stack indices satisfy T[s0] &gt;= T[s1] &gt;= ... &gt;= T[sk]. Each index enters once and leaves at most once: O(n).</text>')

    write_pair(
        "ch08_daily_temperatures_trace",
        H,
        "Daily Temperatures: Decreasing Index Stack State Progression",
        "Deferred resolution of warmer-day offsets on [73, 74, 75, 71, 69, 72, 76, 73]",
        b,
    )


def gen_min_stack_trace():
    H = 390
    b = []

    cols = [
        ("1. push(-2)", ["-2"], ["-2"], "min = -2", "c-blue", "t-blue"),
        ("2. push(0)", ["0", "-2"], ["-2", "-2"], "min = -2", "c-teal", "t-teal"),
        ("3. push(-3)", ["-3", "0", "-2"], ["-3", "-2", "-2"], "min = -3", "c-purple", "t-purple"),
        ("4. pop()", ["0", "-2"], ["-2", "-2"], "restores -2", "c-green", "t-green"),
    ]
    col_w = 176
    gap = 13
    sx = 28

    for idx, (op, vals, mins, badge, cls, tcls) in enumerate(cols):
        x = sx + idx * (col_w + gap)
        b.append(f'  <rect class="{cls}" x="{x}" y="84" width="{col_w}" height="196" rx="10"/>')
        b.append(f'  <text class="monob {tcls}" x="{x + col_w/2:.0f}" y="106" text-anchor="middle">{escape(op)}</text>')
        b.append(f'  <text class="small muted" x="{x + 44}" y="126" text-anchor="middle">val</text>')
        b.append(f'  <text class="small muted" x="{x + 132}" y="126" text-anchor="middle">min</text>')

        # Draw stacked cells from bottom (y=234) upward
        n = len(vals)
        for j in range(n):
            # vals[0] is top, vals[-1] is bottom
            level_from_bottom = n - 1 - j
            cy = 216 - level_from_bottom * 32
            b.append(f'  <rect class="card" x="{x + 12}" y="{cy}" width="66" height="26" rx="5"/>')
            b.append(f'  <text class="monob" x="{x + 45}" y="{cy + 18}" text-anchor="middle">{vals[j]}</text>')
            b.append(f'  <rect class="card" x="{x + 98}" y="{cy}" width="66" height="26" rx="5"/>')
            b.append(f'  <text class="monob {tcls}" x="{x + 131}" y="{cy + 18}" text-anchor="middle">{mins[j]}</text>')

        b.append(f'  <text class="small {tcls}" x="{x + col_w/2:.0f}" y="266" text-anchor="middle">{escape(badge)}</text>')
        if idx < len(cols) - 1:
            b.append(arrow(x + col_w + 1, 180, x + col_w + gap - 1, 180, tone="wire"))

    b.append('  <rect class="c-gray" x="28" y="298" width="744" height="74" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="322">Prefix-Minimum Lockstep Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="346">At depth k, minStack[k] = min(valStack[0..k]). Popping both stacks simultaneously restores the prior minimum in O(1).</text>')

    write_pair(
        "ch08_min_stack_trace",
        H,
        "Min Stack: Synchronized Dual-Stack Prefix-Minimum Evolution",
        "Lockstep push and pop transitions guaranteeing O(1) getMin without rescanning",
        b,
    )


def gen_basic_calculator_iii_trace():
    H = 410
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Expression:  2 * ( 5 + 5 * 2 ) / 3 + ( 6 / 2 + 8 )  =  21</text>')

    # Outer call frame
    b.append('  <rect class="c-blue" x="28" y="108" width="744" height="192" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="130">Outer Frame: eval(s, idx=0)   |   Pending terms stack: [ +2*15/3 ] -&gt; [ 10, +11 ] -&gt; sum = 21</text>')

    # Inner frame 1
    b.append('  <rect class="c-purple" x="48" y="146" width="332" height="136" rx="9"/>')
    b.append('  <text class="monob t-purple" x="64" y="168">Recursive Frame 1: ( 5 + 5 * 2 )</text>')
    b.append('  <text class="mono" x="64" y="194">1. read 5, op=\'+\'  -&gt; stack = [5]</text>')
    b.append('  <text class="mono" x="64" y="216">2. read 5, op=\'+\'  -&gt; stack = [5, 5]</text>')
    b.append('  <text class="mono" x="64" y="238">3. read 2, op=\'*\'  -&gt; pop 5, push 5*2=10</text>')
    b.append('  <text class="monob t-green" x="64" y="264">hit \')\' -&gt; return sum([5, 10]) = 15</text>')

    # Inner frame 2
    b.append('  <rect class="c-teal" x="418" y="146" width="334" height="136" rx="9"/>')
    b.append('  <text class="monob t-teal" x="434" y="168">Recursive Frame 2: ( 6 / 2 + 8 )</text>')
    b.append('  <text class="mono" x="434" y="194">1. read 6, op=\'+\'  -&gt; stack = [6]</text>')
    b.append('  <text class="mono" x="434" y="216">2. read 2, op=\'/\'  -&gt; pop 6, push 6/2=3</text>')
    b.append('  <text class="mono" x="434" y="238">3. read 8, op=\'+\'  -&gt; stack = [3, 8]</text>')
    b.append('  <text class="monob t-green" x="434" y="264">hit \')\' -&gt; return sum([3, 8]) = 11</text>')

    # Arrow showing shared index advancement
    b.append(arrow(382, 214, 416, 214, tone="amber"))
    b.append('  <text class="small t-amber" x="399" y="204" text-anchor="middle">idx</text>')

    # Footer
    b.append('  <rect class="c-gray" x="28" y="316" width="744" height="74" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="340">Two-Level Precedence &amp; Shared Cursor Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="364">Immediate folding of * and / collapses multiplicative terms on the local stack; + and - defer to frame return. Every index advances once: O(n).</text>')

    write_pair(
        "ch08_basic_calculator_iii_trace",
        H,
        "Basic Calculator III: Recursive Frames and Operator Precedence",
        "Single-pass shared-cursor evaluation folding multiplicative terms immediately and deferring addition",
        b,
    )


def gen_sum_of_subarray_minimums_trace():
    H = 400
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Contribution Decomposition on Duplicate Values: arr = [3, 1, 2, 1]</text>')

    arr = [3, 1, 2, 1]
    left = [1, 2, 1, 2]   # strict < on left: i=0 -> 1, i=1 -> 2, i=2 -> 1, i=3 -> (3-1)=2
    right = [1, 3, 1, 1]  # non-strict <= on right: i=0 -> 1, i=1 -> (4-1)=3, i=2 -> 1, i=3 -> 1
    contrib = [a * l * r for a, l, r in zip(arr, left, right)]

    cw = 166
    gap = 20
    sx = 38
    for i in range(4):
        x = sx + i * (cw + gap)
        cls = "c-green" if i == 1 else ("c-amber" if i == 3 else "c-blue")
        tcls = "t-green" if i == 1 else ("t-amber" if i == 3 else "t-blue")
        b.append(f'  <rect class="{cls}" x="{x}" y="108" width="{cw}" height="122" rx="9"/>')
        b.append(f'  <text class="monob {tcls}" x="{x + cw/2:.0f}" y="132" text-anchor="middle">i = {i}  (val = {arr[i]})</text>')
        b.append(f'  <text class="mono" x="{x + 12}" y="158">left (strict &lt;):  {left[i]}</text>')
        b.append(f'  <text class="mono" x="{x + 12}" y="180">right (&lt;= stop): {right[i]}</text>')
        b.append(f'  <text class="monob {tcls}" x="{x + cw/2:.0f}" y="212" text-anchor="middle">{arr[i]} x {left[i]} x {right[i]} = {contrib[i]}</text>')

    # Ownership partition bar
    b.append('  <rect class="c-purple" x="28" y="246" width="744" height="44" rx="8"/>')
    b.append('  <text class="monob t-purple" x="46" y="273">Tie-Break Rule: Subarrays containing BOTH arr[1]=1 and arr[3]=1 belong ONLY to i = 1 (leftmost min).</text>')

    # Footer
    b.append('  <rect class="c-gray" x="28" y="306" width="744" height="74" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="330">Asymmetric Strict / Non-Strict Monotonic Stack Invariant</text>')
    b.append('  <text class="mono muted" x="46" y="354">Total = 3 + 6 + 2 + 2 = 13. Strict (&lt;) on one side and non-strict (&lt;=) on the other partitions all n(n+1)/2 subarrays uniquely.</text>')

    write_pair(
        "ch08_sum_of_subarray_minimums_trace",
        H,
        "Sum of Subarray Minimums: Asymmetric Boundary Tie-Breaking",
        "Partitioning duplicate minimums across arr = [3, 1, 2, 1] without double-counting",
        b,
    )


if __name__ == "__main__":
    gen_largest_rectangle_trace()
    gen_daily_temperatures_trace()
    gen_min_stack_trace()
    gen_basic_calculator_iii_trace()
    gen_sum_of_subarray_minimums_trace()
    print("Generated 5 secondary Light + Dark SVG pairs for Chapter 08.")
