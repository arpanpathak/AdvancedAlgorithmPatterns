#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 09
(Strings) using tools/figkit.py.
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


def gen_kmp_trace():
    H = 420
    b = []
    # Top panel: LPS array for "aabaaf"
    b.append('  <text class="monob t-blue" x="28" y="92">1. Precomputed LPS Table for needle = "aabaaf"</text>')
    chars = list("aabaaf")
    lps = [0, 1, 0, 1, 2, 0]
    x0, cw = 130, 56
    b.append('  <text class="small muted" x="28" y="122">Index j</text>')
    b.append('  <text class="small muted" x="28" y="152">needle[j]</text>')
    b.append('  <text class="small muted" x="28" y="182">lps[j]</text>')
    for idx, (ch, val) in enumerate(zip(chars, lps)):
        cx = x0 + idx * cw
        b.append(f'  <text class="small muted" x="{cx + cw/2:.0f}" y="122" text-anchor="middle">{idx}</text>')
        cls = "c-teal" if idx in (0, 1, 3, 4) else "c-gray"
        b.append(f'  <rect class="{cls}" x="{cx}" y="132" width="{cw-6}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{cx + (cw-6)/2:.0f}" y="151" text-anchor="middle">{ch}</text>')
        lcls = "c-amber" if idx == 4 else "c-blue"
        b.append(f'  <rect class="{lcls}" x="{cx}" y="164" width="{cw-6}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{cx + (cw-6)/2:.0f}" y="183" text-anchor="middle">{val}</text>')

    b.append('  <rect class="c-gray" x="492" y="106" width="280" height="86" rx="8"/>')
    b.append('  <text class="monob t-amber" x="508" y="130">Border Invariant at j = 4</text>')
    b.append('  <text class="small muted" x="508" y="152">Prefix "aa" == Suffix "aa" of "aabaa"</text>')
    b.append('  <text class="small muted" x="508" y="172">Mismatch at j=5 =&gt; j = lps[4] = 2</text>')

    # Middle panel: Haystack alignment before & after fallback
    b.append('  <text class="monob t-purple" x="28" y="224">2. Search Trace on haystack = "aabaabaafa" (i Never Retreats)</text>')
    hay = list("aabaabaafa")
    hx0, hcw = 130, 56
    b.append('  <text class="small muted" x="28" y="256">haystack</text>')
    for idx, ch in enumerate(hay):
        cx = hx0 + idx * hcw
        b.append(f'  <text class="small muted" x="{cx + (hcw-6)/2:.0f}" y="238" text-anchor="middle">{idx}</text>')
        cls = "c-green" if 3 <= idx <= 8 else "c-gray"
        b.append(f'  <rect class="{cls}" x="{cx}" y="244" width="{hcw-6}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{cx + (hcw-6)/2:.0f}" y="263" text-anchor="middle">{ch}</text>')

    # Row 1: Initial alignment fails at i=5, j=5
    b.append('  <text class="small muted" x="28" y="298">Align 1</text>')
    for idx, ch in enumerate(chars):
        cx = hx0 + idx * hcw
        cls = "c-red" if idx == 5 else "c-blue"
        b.append(f'  <rect class="{cls}" x="{cx}" y="280" width="{hcw-6}" height="26" rx="6"/>')
        b.append(f'  <text class="mono" x="{cx + (hcw-6)/2:.0f}" y="298" text-anchor="middle">{ch}</text>')
    b.append('  <text class="small t-red" x="480" y="298">Mismatch i=5 (\'b\' != \'f\')</text>')

    # Row 2: Shifted alignment via lps[4] = 2
    b.append('  <text class="small muted" x="28" y="336">Fallback</text>')
    for idx, ch in enumerate(chars):
        cx = hx0 + (idx + 3) * hcw
        cls = "c-teal" if idx < 2 else "c-green"
        b.append(f'  <rect class="{cls}" x="{cx}" y="318" width="{hcw-6}" height="26" rx="6"/>')
        b.append(f'  <text class="mono" x="{cx + (hcw-6)/2:.0f}" y="336" text-anchor="middle">{ch}</text>')
    b.append(arrow(hx0 + 5 * hcw + 25, 306, hx0 + 5 * hcw + 25, 318, tone="amber"))

    # Bottom invariant strip
    b.append('  <rect class="c-gray" x="28" y="360" width="744" height="44" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="387">Teal cells [3..4] ("aa") are reused without re-comparison; match completes at i=9 =&gt; return 9 - 6 = 3.</text>')

    write_pair(
        "ch09_find_the_index_of_the_first_occurrence_kmp_trace",
        H,
        "KMP Algorithm: LPS Border Reuse and Zero-Backtrack Shift",
        'Tracing needle = "aabaaf" inside haystack = "aabaabaafa" through fallback j = lps[4] = 2',
        b,
    )


def gen_lps_palindrome_trace():
    H = 400
    b = []
    s = list("babad")
    x0, cw = 180, 96

    b.append('  <text class="monob t-blue" x="28" y="92">Input String s = "babad" (5 Character Centers + 4 Gap Centers = 9 Total)</text>')
    for i, ch in enumerate(s):
        cx = x0 + i * cw
        b.append(f'  <text class="small muted" x="{cx + 36}" y="114" text-anchor="middle">i = {i}</text>')
        cls = "c-green" if i in (0, 1, 2) else "c-gray"
        b.append(f'  <rect class="{cls}" x="{cx}" y="122" width="72" height="36" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx + 36}" y="146" text-anchor="middle">{ch}</text>')
        if i < len(s) - 1:
            gx = cx + 84
            b.append(f'  <circle cx="{gx}" cy="140" r="4" class="a-purple"/>')

    # Expansion rows
    rows = [
        ("Center (1, 1) [odd]", 0, 2, "c-green", 'l=0, r=2: "bab" (len=3) -> start = 1 - (3-1)/2 = 0'),
        ("Center (1, 2) [even]", 1, 2, "c-red", "s[1]='a' != s[2]='b' -> len=0 (immediate stop)"),
        ("Center (2, 2) [odd]", 1, 3, "c-teal", 'l=1, r=3: "aba" (len=3) -> ties maxLength=3'),
        ("Center (3, 3) [odd]", 3, 3, "c-blue", 'l=3, r=3: "a" (len=1) -> s[2]=\'b\' != s[4]=\'d\''),
    ]
    y = 186
    for label, l_idx, r_idx, cls, note in rows:
        b.append(f'  <text class="monob" x="28" y="{y + 20}">{escape(label)}</text>')
        rx = x0 + l_idx * cw
        rw = (r_idx - l_idx) * cw + 72
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="{rw}" height="30" rx="7"/>')
        b.append(f'  <text class="small" x="{rx + rw/2:.0f}" y="{y + 19}" text-anchor="middle">{escape(note[:24])}</text>')
        y += 44

    b.append('  <rect class="c-gray" x="28" y="344" width="744" height="42" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="370">O(n^2) time, O(1) space: outward expansion validates symmetry incrementally without an n x n DP table.</text>')

    write_pair(
        "ch09_longest_palindromic_substring_trace",
        H,
        "Longest Palindromic Substring: Odd and Even Center Expansions",
        'Comparing single-character centers (i, i) and gap centers (i, i + 1) across s = "babad"',
        b,
    )


def gen_text_justification_trace():
    H = 400
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">16-Column Line Buffers (maxWidth = 16)</text>')

    # Column ruler
    rx0, colw = 136, 36
    for c in range(16):
        cx = rx0 + c * colw
        b.append(f'  <text class="small muted" x="{cx + colw/2:.0f}" y="114" text-anchor="middle">{c}</text>')

    lines = [
        ("Line 0 (Full)", "This    is    an", "spaces=8, gaps=2 -> base=4, extra=0 (4, 4)"),
        ("Line 1 (Full)", "example  of text", "spaces=3, gaps=2 -> base=1, extra=1 (2, 1)"),
        ("Line 2 (Last)", "justification.  ", "last line -> left-justified + 2 trailing spaces"),
    ]
    y = 126
    for lbl, text, rule in lines:
        b.append(f'  <text class="monob" x="28" y="{y + 22}">{lbl}</text>')
        for i, ch in enumerate(text):
            cx = rx0 + i * colw
            cls = "c-amber" if ch == " " else "c-blue"
            disp = "_" if ch == " " else ch
            b.append(f'  <rect class="{cls}" x="{cx}" y="{y}" width="{colw-3}" height="32" rx="5"/>')
            b.append(f'  <text class="monob" x="{cx + (colw-3)/2:.0f}" y="{y + 21}" text-anchor="middle">{escape(disp)}</text>')
        b.append(f'  <text class="small muted" x="{rx0}" y="{y + 50}">{escape(rule)}</text>')
        y += 76

    b.append('  <rect class="c-gray" x="28" y="346" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="371">Amber cells denote allocated spaces: leftmost extra = spaces % gaps slots receive base + 1 spaces.</text>')

    write_pair(
        "ch09_text_justification_trace",
        H,
        "Text Justification: Quotient-Remainder Space Distribution",
        'Column-by-column allocation across three lines of maxWidth = 16 (full vs. last-line rules)',
        b,
    )


def gen_valid_number_trace():
    H = 390
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Deterministic State Progression for s = "-12.3e+4"</text>')

    # State nodes horizontally
    states = [
        ("S0: Start", 44, 134, "c-gray"),
        ("S1: Sign", 168, 134, "c-blue"),
        ("S2: Int", 292, 134, "c-green"),
        ("S3: Frac", 416, 134, "c-green"),
        ("S4: Exp", 540, 134, "c-amber"),
        ("S5: ExpInt", 664, 134, "c-green"),
    ]
    sw, sh = 96, 44
    edges = [
        (0, 1, "'-'"),
        (1, 2, "'1','2'"),
        (2, 3, "'.','3'"),
        (3, 4, "'e','+'"),
        (4, 5, "'4'"),
    ]
    for u, v, lbl in edges:
        x1 = states[u][1] + sw
        y1 = states[u][2] + sh / 2
        x2 = states[v][1]
        y2 = states[v][2] + sh / 2
        b.append(arrow(x1, y1, x2, y2, tone="blue"))
        b.append(f'  <text class="small t-purple" x="{(x1+x2)/2:.0f}" y="{y1 - 10:.0f}" text-anchor="middle">{escape(lbl)}</text>')

    for name, x, y, cls in states:
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{sw}" height="{sh}" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + sw/2:.0f}" y="{y + 27}" text-anchor="middle">{escape(name)}</text>')

    # Flag table summary box
    b.append('  <rect class="c-gray" x="28" y="212" width="744" height="152" rx="10"/>')
    b.append('  <text class="monob t-blue" x="46" y="238">Four-Flag Invariant Snapshot</text>')
    lines = [
        'After "-":      hasNum=F  hasDot=F  hasE=F  hasDigitsAfterE=F   (valid sign at index 0)',
        'After "12.3":   hasNum=T  hasDot=T  hasE=F  hasDigitsAfterE=T   (accepting mantissa)',
        'After "e+":     hasNum=T  hasDot=T  hasE=T  hasDigitsAfterE=F   (reset blocks dangling "e+")',
        'After "4":      hasNum=T  hasDot=T  hasE=T  hasDigitsAfterE=T   (final return: T && T = true)',
    ]
    ly = 266
    for ln in lines:
        b.append(f'  <text class="mono muted" x="46" y="{ly}">{escape(ln)}</text>')
        ly += 24

    write_pair(
        "ch09_valid_number_trace",
        H,
        "Valid Number: DFA Transitions and Boolean Flag Invariants",
        'Tracing "-12.3e+4" through accepting states (green) and mandatory post-exponent digit reset (amber)',
        b,
    )


def gen_matching_subseq_trace():
    H = 410
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">Event-Driven 26-Bucket Transitions on s = "abcde"</text>')

    cols = [
        ("Init", 36, [("a:", "a, acd, ace", "c-blue"), ("b:", "bb", "c-purple")], "count = 0"),
        ("Read 'a'", 184, [("b:", "bb", "c-purple"), ("c:", "cd, ce", "c-teal"), ("Done:", '"a"', "c-green")], "count = 1"),
        ("Read 'b'", 332, [("b:", "b (re-q)", "c-amber"), ("c:", "cd, ce", "c-teal")], "count = 1"),
        ("Read 'c'", 480, [("b:", "b", "c-amber"), ("d:", "d", "c-teal"), ("e:", "e", "c-teal")], "count = 1"),
        ("Read 'd','e'", 628, [("b:", "b (left)", "c-red"), ("Done:", '"acd","ace"', "c-green")], "count = 3"),
    ]
    cw = 134
    for idx, (hdr, x, boxes, cnt) in enumerate(cols):
        b.append(f'  <text class="monob t-blue" x="{x + cw/2:.0f}" y="122" text-anchor="middle">{escape(hdr)}</text>')
        b.append(f'  <line class="hair" x1="{x}" y1="130" x2="{x+cw}" y2="130"/>')
        by = 144
        for key, val, cls in boxes:
            b.append(f'  <rect class="{cls}" x="{x}" y="{by}" width="{cw}" height="44" rx="8"/>')
            b.append(f'  <text class="monob" x="{x + cw/2:.0f}" y="{by + 18}" text-anchor="middle">{escape(key)}</text>')
            b.append(f'  <text class="small" x="{x + cw/2:.0f}" y="{by + 35}" text-anchor="middle">{escape(val)}</text>')
            by += 54
        b.append(f'  <text class="monob t-green" x="{x + cw/2:.0f}" y="324" text-anchor="middle">{escape(cnt)}</text>')
        if idx < len(cols) - 1:
            b.append(arrow(x + cw + 2, 210, x + cw + 12, 210, tone="wire"))

    b.append('  <rect class="c-gray" x="28" y="344" width="744" height="46" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="372">Queue-size snapshot prevents "bb" from consuming a single \'b\' twice; total work is O(|s| + sum |w|).</text>')

    write_pair(
        "ch09_number_of_matching_subsequences_trace",
        H,
        "Number of Matching Subsequences: 26-Bucket State Migration",
        'Advancing words = ["a", "bb", "acd", "ace"] in a single pass over s = "abcde"',
        b,
    )


def main():
    gen_kmp_trace()
    gen_lps_palindrome_trace()
    gen_text_justification_trace()
    gen_valid_number_trace()
    gen_matching_subseq_trace()
    print("Generated 5 secondary Light + Dark SVG pairs for Chapter 09.")


if __name__ == "__main__":
    main()
