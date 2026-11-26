#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 15
(Sliding Window) using tools/figkit.py.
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


def gen_longest_substring_trace():
    H = 420
    b = []

    # Left panel: Direct jump on s = "pwwkew"
    b.append('  <text class="monob t-blue" x="28" y="92">1. Direct Boundary Jump on s = "pwwkew"</text>')
    chars = list("pwwkew")
    states = [
        ("i=1", 0, 1, "c-blue", "start=0, len=2 (pw)"),
        ("i=2", 2, 2, "c-amber", "dup 'w' at 1 -> start=2"),
        ("i=4", 2, 4, "c-teal", "start=2, len=3 (wke)"),
        ("i=5", 3, 5, "c-green", "dup 'w' at 2 -> start=3 (kew)"),
    ]
    x0, cw, ch = 84, 42, 30
    for idx, ch_val in enumerate(chars):
        b.append(f'  <text class="small muted" x="{x0 + idx*cw + cw/2:.0f}" y="114" text-anchor="middle">{idx}</text>')

    for row, (step, l, r, active_cls, note) in enumerate(states):
        ry = 124 + row * 48
        b.append(f'  <text class="monob muted" x="28" y="{ry + 20}">{step}</text>')
        for idx, ch_val in enumerate(chars):
            cx = x0 + idx * cw
            cls = active_cls if l <= idx <= r else "c-gray"
            b.append(f'  <rect class="{cls}" x="{cx}" y="{ry}" width="{cw-4}" height="{ch}" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + (cw-4)/2:.0f}" y="{ry + 20}" text-anchor="middle">{ch_val}</text>')
        b.append(f'  <text class="small muted" x="{x0 + 6*cw + 10}" y="{ry + 20}">{escape(note)}</text>')

    # Right/bottom panel: Why max(start, lastIndex[c] + 1) is mandatory on "abba"
    b.append('  <rect class="c-red" x="28" y="324" width="744" height="76" rx="10"/>')
    b.append('  <text class="monob t-red" x="44" y="348">Monotonicity Guard on s = "abba" (Stale lastIndex Trap)</text>')
    b.append('  <text class="small" x="44" y="370">At i=2 (\'b\'): start jumps to last[\'b\']+1 = 2.  At i=3 (\'a\'): last[\'a\'] = 0 is OUTSIDE [2, 3].</text>')
    b.append('  <text class="monob t-blue" x="44" y="390">start = max(2, 0 + 1) = 2   (without max, start would retreat to 1 and include duplicate \'b\'s)</text>')

    write_pair(
        "ch15_longest_substring_without_repeating_characters_trace",
        H,
        "Longest Substring Without Repeating Characters: Last-Index Jump Trace",
        "Advancing the left boundary directly past duplicates while guarding against stale indices",
        b,
    )


def gen_min_window_substring_trace():
    H = 440
    b = []

    s = "ADOBECODEBANC"
    x0, cw, ch = 92, 46, 28
    b.append('  <text class="monob t-blue" x="28" y="90">Target t = "ABC"  (targetMap = {A:1, B:1, C:1}, required = 3)</text>')

    for idx, c in enumerate(s):
        b.append(f'  <text class="small muted" x="{x0 + idx*cw + (cw-4)/2:.0f}" y="114" text-anchor="middle">{idx}</text>')

    stages = [
        ("Expand 1", 0, 5, "c-blue", "formed=3: valid [0..5] \"ADOBEC\" (len 6) -> record best=6"),
        ("Contract 1", 1, 5, "c-amber", "evict s[0]='A' -> window[A]=0 < 1 -> formed=2 (stop)"),
        ("Expand 2", 1, 10, "c-purple", "s[9]='B' (count 2), s[10]='A' -> formed=3 [1..10] (len 10)"),
        ("Contract 2", 6, 10, "c-amber", "evict D,O,B(2->1),E, then C(1->0) -> formed=2 (stop)"),
        ("Optimal", 9, 12, "c-green", "s[12]='C' -> formed=3; contract O,D,E -> [9..12] \"BANC\" (len 4)"),
    ]

    for row, (label, l, r, cls, desc) in enumerate(stages):
        ry = 124 + row * 56
        b.append(f'  <text class="monob muted" x="28" y="{ry + 19}">{label}</text>')
        for idx, c in enumerate(s):
            cx = x0 + idx * cw
            c_cls = cls if l <= idx <= r else "c-gray"
            b.append(f'  <rect class="{c_cls}" x="{cx}" y="{ry}" width="{cw-4}" height="{ch}" rx="5"/>')
            b.append(f'  <text class="monob" x="{cx + (cw-4)/2:.0f}" y="{ry + 19}" text-anchor="middle">{c}</text>')
        b.append(f'  <text class="small muted" x="{x0}" y="{ry + 44}">{escape(desc)}</text>')

    b.append('  <rect class="c-gray" x="28" y="398" width="744" height="30" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="418">Invariant: formed increments only when window[c] == target[c], and decrements only when leaving equality.</text>')

    write_pair(
        "ch15_minimum_window_substring_trace",
        H,
        "Minimum Window Substring: Expand-Contract Cycles and formed Transitions",
        "Tracking threshold crossings on s = \"ADOBECODEBANC\", t = \"ABC\" to isolate \"BANC\"",
        b,
    )


def gen_char_replacement_trace():
    H = 420
    b = []

    s = "AABABBA"
    x0, cw, ch = 82, 52, 30
    b.append('  <text class="monob t-blue" x="28" y="92">Input s = "AABABBA", k = 1  (Valid iff windowLen - maxCount &lt;= 1)</text>')

    for idx, c in enumerate(s):
        b.append(f'  <text class="small muted" x="{x0 + idx*cw + (cw-6)/2:.0f}" y="116" text-anchor="middle">{idx}</text>')

    rows = [
        ("r=2", 0, 2, "c-teal", "len=3, maxC=2 (A:2,B:1) -> 3-2=1 <= 1  [GROW]"),
        ("r=3", 0, 3, "c-green", "len=4, maxC=3 (A:3,B:1) -> 4-3=1 <= 1  [BEST=4]"),
        ("r=4", 1, 4, "c-amber", "raw len=5, 5-3=2 > 1 -> shift left=1   [HOLD 4]"),
        ("r=5", 2, 5, "c-amber", "raw len=5, 5-3=2 > 1 -> shift left=2   [HOLD 4]"),
        ("r=6", 3, 6, "c-amber", "raw len=5, 5-3=2 > 1 -> shift left=3   [HOLD 4]"),
    ]

    for row, (step, l, r, cls, desc) in enumerate(rows):
        ry = 126 + row * 44
        b.append(f'  <text class="monob muted" x="28" y="{ry + 20}">{step}</text>')
        for idx, c in enumerate(s):
            cx = x0 + idx * cw
            c_cls = cls if l <= idx <= r else "c-gray"
            b.append(f'  <rect class="{c_cls}" x="{cx}" y="{ry}" width="{cw-6}" height="{ch}" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + (cw-6)/2:.0f}" y="{ry + 20}" text-anchor="middle">{c}</text>')
        b.append(f'  <text class="small muted" x="{x0 + 7*cw + 8}" y="{ry + 20}">{escape(desc)}</text>')

    b.append('  <rect class="c-purple" x="28" y="352" width="744" height="52" rx="10"/>')
    b.append('  <text class="monob t-purple" x="44" y="374">Why Monotonic maxCount Never Overstates the Answer</text>')
    b.append('  <text class="small" x="44" y="394">To grow from length 4 to 5, a window needs a true frequency &gt;= 4 (since 5 - 3 = 2 &gt; 1). Stale maxCount = 3 only holds width 4.</text>')

    write_pair(
        "ch15_longest_repeating_character_replacement_trace",
        H,
        "Longest Repeating Character Replacement: Non-Shrinking Window Trace",
        "Single-step left shifts preserve the maximum valid width without recomputing maxCount",
        b,
    )


def gen_sliding_window_max_trace():
    H = 440
    b = []

    b.append('  <text class="monob t-blue" x="28" y="90">Input nums = [1, 3, -1, -3, 5, 3, 6, 7], k = 3  (Deque stores indices; values strictly decreasing)</text>')

    # Header row
    cols = [("Step", 28), ("Window [l..r]", 100), ("Evictions", 252), ("Deque idx (val)", 478), ("Output", 698)]
    b.append('  <rect class="c-gray" x="28" y="104" width="744" height="28" rx="6"/>')
    for text, x in cols:
        b.append(f'  <text class="monob muted" x="{x + 6}" y="123">{text}</text>')

    steps = [
        ("i=0 (1)", "[1]", "none", "[0(1)]", "-", "c-gray"),
        ("i=1 (3)", "[1, 3]", "back: pop 0 (1<=3)", "[1(3)]", "-", "c-amber"),
        ("i=2 (-1)", "[1, 3, -1]", "none (-1 < 3)", "[1(3), 2(-1)]", "3", "c-green"),
        ("i=3 (-3)", "[3, -1, -3]", "none (1 > 3-3)", "[1(3), 2(-1), 3(-3)]", "3", "c-green"),
        ("i=4 (5)", "[-1, -3, 5]", "front: 1; back: 3,2", "[4(5)]", "5", "c-purple"),
        ("i=5 (3)", "[-3, 5, 3]", "none (3 < 5)", "[4(5), 5(3)]", "5", "c-green"),
        ("i=6 (6)", "[5, 3, 6]", "back: pop 5,4 (<=6)", "[6(6)]", "6", "c-amber"),
        ("i=7 (7)", "[3, 6, 7]", "back: pop 6 (6<=7)", "[7(7)]", "7", "c-amber"),
    ]

    for idx, (st, win, ev, dq, out, cls) in enumerate(steps):
        ry = 138 + idx * 32
        if idx % 2 == 1:
            b.append(f'  <rect class="c-gray" x="28" y="{ry}" width="744" height="28" rx="5" opacity="0.45"/>')
        b.append(f'  <text class="mono" x="34" y="{ry + 19}">{st}</text>')
        b.append(f'  <text class="mono muted" x="106" y="{ry + 19}">{win}</text>')
        ev_tone = " t-red" if "front" in ev else (" t-amber" if "back" in ev else " muted")
        b.append(f'  <text class="small{ev_tone}" x="258" y="{ry + 19}">{escape(ev)}</text>')
        b.append(f'  <text class="monob t-blue" x="484" y="{ry + 19}">{dq}</text>')
        out_cls = "monob t-green" if out != "-" else "small muted"
        b.append(f'  <text class="{out_cls}" x="704" y="{ry + 19}">{out}</text>')

    b.append('  <rect class="c-teal" x="28" y="398" width="744" height="30" rx="8"/>')
    b.append('  <text class="mono t-teal" x="44" y="418">Amortized O(1): every index is pushed once at the back and popped at most once (front expiry or back dominance).</text>')

    write_pair(
        "ch15_sliding_window_maximum_trace",
        H,
        "Sliding Window Maximum: Monotonic Deque Expiration and Dominance",
        "Front expiration removes out-of-range indices; back eviction discards dominated older elements",
        b,
    )


def gen_min_window_subsequence_trace():
    H = 420
    b = []

    s1 = "abcdebdde"
    x0, cw, ch = 128, 62, 32
    b.append('  <text class="monob t-blue" x="28" y="90">Input s1 = "abcdebdde", s2 = "bde"  (Ordered Subsequence Matching)</text>')

    for idx, c in enumerate(s1):
        b.append(f'  <text class="small muted" x="{x0 + idx*cw + (cw-6)/2:.0f}" y="114" text-anchor="middle">{idx}</text>')

    phases = [
        ("1. Forward", {1, 3, 4}, (0, 4), "c-blue", "Match b(1) -> d(3) -> e(4); first complete match ends at end = 4"),
        ("2. Backward", {1, 3, 4}, (1, 4), "c-green", "Walk back from 4: e(4) -> d(3) -> b(1); tightest window [1..4] = \"bcde\" (len 4)"),
        ("3. Forward", {5, 6, 8}, (2, 8), "c-purple", "Resume at i = 1 + 1 = 2; match b(5) -> d(6) -> e(8); ends at end = 8"),
        ("4. Backward", {5, 7, 8}, (5, 8), "c-amber", "Walk back from 8: e(8) -> d(7) -> b(5); window [5..8] = \"bdde\" (len 4, tie -> keep first)"),
    ]

    for row, (label, matched, (l, r), cls, desc) in enumerate(phases):
        ry = 124 + row * 62
        b.append(f'  <text class="monob muted" x="28" y="{ry + 21}">{label}</text>')
        for idx, c in enumerate(s1):
            cx = x0 + idx * cw
            if idx in matched:
                c_cls = cls
            elif l <= idx <= r:
                c_cls = "c-teal"
            else:
                c_cls = "c-gray"
            b.append(f'  <rect class="{c_cls}" x="{cx}" y="{ry}" width="{cw-6}" height="{ch}" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + (cw-6)/2:.0f}" y="{ry + 21}" text-anchor="middle">{c}</text>')
        b.append(f'  <text class="small muted" x="{x0}" y="{ry + 48}">{escape(desc)}</text>')

    b.append('  <rect class="c-gray" x="28" y="376" width="744" height="32" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="397">Key property: backward contraction finds the rightmost start for each end; resuming at start+1 misses no shorter window.</text>')

    write_pair(
        "ch15_minimum_window_subsequence_trace",
        H,
        "Minimum Window Subsequence: Two-Phase Forward-Backward Sweep",
        "Forward scan locates the earliest endpoint; backward scan tightens the starting boundary",
        b,
    )


def main():
    gen_longest_substring_trace()
    gen_min_window_substring_trace()
    gen_char_replacement_trace()
    gen_sliding_window_max_trace()
    gen_min_window_subsequence_trace()
    print("Generated 5 Chapter 15 Light + Dark secondary SVG pairs.")


if __name__ == "__main__":
    main()
