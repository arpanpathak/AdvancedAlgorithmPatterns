#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 13
(Tries) using tools/figkit.py.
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


def gen_implement_trie_trace():
    H = 420
    b = []

    def draw_chain(y, title_txt, title_tone, states, verdict_left, verdict_right):
        b.append(f'  <text class="monob t-{title_tone}" x="28" y="{y}">{escape(title_txt)}</text>')
        labels = ["root", "'a'", "'p'", "'p'", "'l'", "'e'"]
        edges = ["a", "p", "p", "l", "e"]
        x0, step, nw, nh = 34, 124, 92, 46
        ny = y + 14
        for idx, (lbl, (tone, flag)) in enumerate(zip(labels, states)):
            cx = x0 + idx * step
            b.append(f'  <rect class="c-{tone}" x="{cx}" y="{ny}" width="{nw}" height="{nh}" rx="8"/>')
            b.append(f'  <text class="monob" x="{cx + nw/2:.0f}" y="{ny + 19}" text-anchor="middle">{escape(lbl)}</text>')
            b.append(f'  <text class="small muted" x="{cx + nw/2:.0f}" y="{ny + 36}" text-anchor="middle">{escape(flag)}</text>')
            if idx < len(edges):
                b.append(arrow(cx + nw, ny + nh / 2, cx + step, ny + nh / 2, tone="blue"))
                b.append(f'  <text class="small t-blue" x="{cx + nw + (step - nw)/2:.0f}" y="{ny + nh/2 - 6:.0f}" text-anchor="middle">{edges[idx]}</text>')
        b.append(f'  <rect class="c-gray" x="34" y="{ny + 58}" width="356" height="32" rx="7"/>')
        b.append(f'  <text class="mono" x="48" y="{ny + 78}">{escape(verdict_left)}</text>')
        b.append(f'  <rect class="c-gray" x="406" y="{ny + 58}" width="360" height="32" rx="7"/>')
        b.append(f'  <text class="mono" x="420" y="{ny + 78}">{escape(verdict_right)}</text>')

    draw_chain(
        94,
        '1. After insert("apple"): node "app" exists only as an intermediate prefix',
        "amber",
        [("gray", "F"), ("blue", "F"), ("blue", "F"), ("amber", "isWord=F"), ("blue", "F"), ("green", "isWord=T")],
        'search("app") -> isWord == false',
        'startsWith("app") -> node != null (true)',
    )

    draw_chain(
        228,
        '2. After insert("app"): zero new nodes allocated; flag flips on existing node',
        "green",
        [("gray", "F"), ("blue", "F"), ("blue", "F"), ("green", "isWord=T"), ("blue", "F"), ("green", "isWord=T")],
        'search("app") -> isWord == true',
        'search("apple") -> isWord == true',
    )

    # Bottom invariant strip
    b.append('  <rect class="c-gray" x="28" y="362" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="387">Operational contract: startsWith checks path existence; search additionally requires isWord == true.</text>')

    write_pair(
        "ch13_implement_trie_trace",
        H,
        "Implement Trie: Prefix Sharing and the isWord Terminator Invariant",
        'Distinguishing exact word membership from prefix existence across insert("apple") and insert("app")',
        b,
    )


def gen_word_break_trace():
    H = 430
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">1. String Indices and Memo Table dp[i] = canSegment(s[i..])</text>')
    chars = list("catsandog") + ["END"]
    dp_vals = ["F", "-", "-", "F", "F", "-", "-", "F", "-", "T"]
    dp_tones = ["red", "gray", "gray", "red", "red", "gray", "gray", "red", "gray", "green"]
    x0, cw = 34, 73
    for i, (ch, dv, dt) in enumerate(zip(chars, dp_vals, dp_tones)):
        cx = x0 + i * cw
        b.append(f'  <text class="small muted" x="{cx + 32}" y="114" text-anchor="middle">i={i}</text>')
        b.append(f'  <rect class="c-blue" x="{cx}" y="120" width="64" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{cx + 32}" y="140" text-anchor="middle">{escape(ch)}</text>')
        b.append(f'  <rect class="c-{dt}" x="{cx}" y="154" width="64" height="26" rx="6"/>')
        b.append(f'  <text class="small" x="{cx + 32}" y="171" text-anchor="middle">dp={dv}</text>')

    # Middle panel: Converging paths and memo hit
    b.append('  <text class="monob t-purple" x="28" y="210">2. Overlapping Suffix Convergence at i = 7 ("og")</text>')

    # Path A: 0 -> 4 -> 7
    b.append('  <rect class="c-teal" x="34" y="226" width="110" height="38" rx="8"/>')
    b.append('  <text class="monob" x="89" y="249" text-anchor="middle">i=0 "cats.."</text>')

    b.append('  <rect class="c-amber" x="224" y="226" width="136" height="38" rx="8"/>')
    b.append('  <text class="monob" x="292" y="249" text-anchor="middle">i=4 "andog"</text>')

    b.append('  <rect class="c-amber" x="224" y="294" width="136" height="38" rx="8"/>')
    b.append('  <text class="monob" x="292" y="317" text-anchor="middle">i=3 "sandog"</text>')

    b.append('  <rect class="c-red" x="454" y="256" width="138" height="44" rx="8"/>')
    b.append('  <text class="monob" x="523" y="275" text-anchor="middle">i=7 "og"</text>')
    b.append('  <text class="small muted" x="523" y="292" text-anchor="middle">dp[7] = false</text>')

    b.append('  <rect class="c-gray" x="618" y="226" width="154" height="106" rx="8"/>')
    b.append('  <text class="monob t-red" x="630" y="250">Trie Break &amp; Cache</text>')
    b.append('  <text class="small muted" x="630" y="274">root has no \'o\' edge</text>')
    b.append('  <text class="small muted" x="630" y="294">loop breaks in O(1)</text>')
    b.append('  <text class="small t-green" x="630" y="316">Path B hits dp[7] cache</text>')

    # Arrows
    b.append(arrow(144, 245, 224, 245, tone="teal"))
    b.append('  <text class="small t-teal" x="184" y="238" text-anchor="middle">"cats"</text>')

    b.append(arrow(144, 256, 224, 310, tone="blue"))
    b.append('  <text class="small t-blue" x="172" y="302" text-anchor="middle">"cat"</text>')

    b.append(arrow(360, 245, 454, 270, tone="amber"))
    b.append('  <text class="small t-amber" x="406" y="246" text-anchor="middle">"and"</text>')

    b.append(arrow(360, 313, 454, 286, tone="purple", dash=True))
    b.append('  <text class="small t-purple" x="408" y="316" text-anchor="middle">"sand" (hit)</text>')

    b.append(arrow(592, 278, 618, 278, tone="red"))

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="370" width="744" height="42" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="396">Each index i is evaluated at most once; missing Trie edges break the inner walk without scanning wordDict.</text>')

    write_pair(
        "ch13_word_break_trace",
        H,
        "Word Break: Trie-Guided Suffix DAG and Memoized Pruning",
        'Tracing s = "catsandog" against wordDict = ["cats", "dog", "sand", "and", "cat"]',
        b,
    )


def gen_add_search_words_trace():
    H = 420
    b = []

    # Left panel: Compact Trie for bad, dad, mad
    b.append('  <text class="monob t-blue" x="28" y="92">1. Stored Trie: {"bad", "dad", "mad"}</text>')
    nodes = {
        "root": (160, 114, "root", "c-gray"),
        "b": (76, 178, "'b'", "c-green"),
        "d": (160, 178, "'d'", "c-amber"),
        "m": (244, 178, "'m'", "c-amber"),
        "ba": (76, 240, "'a'", "c-green"),
        "da": (160, 240, "'a'", "c-gray"),
        "ma": (244, 240, "'a'", "c-gray"),
        "bad": (76, 302, "'d' *", "c-green"),
        "dad": (160, 302, "'d' *", "c-gray"),
        "mad": (244, 302, "'d' *", "c-gray"),
    }
    edges = [
        ("root", "b", "green", False),
        ("root", "d", "amber", True),
        ("root", "m", "amber", True),
        ("b", "ba", "green", False),
        ("ba", "bad", "green", False),
        ("d", "da", "wire", False),
        ("da", "dad", "wire", False),
        ("m", "ma", "wire", False),
        ("ma", "mad", "wire", False),
    ]
    nw, nh = 62, 34
    for u, v, tone, dash in edges:
        x1, y1 = nodes[u][0], nodes[u][1] + nh
        x2, y2 = nodes[v][0], nodes[v][1]
        b.append(arrow(x1, y1, x2, y2, tone=tone, dash=dash))
    for _, (cx, y, txt, cls) in nodes.items():
        b.append(f'  <rect class="{cls}" x="{cx - nw/2:.0f}" y="{y}" width="{nw}" height="{nh}" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{y + 22}" text-anchor="middle">{escape(txt)}</text>')

    # Right panel: Call trace for search(".ad")
    b.append('  <text class="monob t-purple" x="320" y="92">2. DFS Frame Trace for search(".ad")</text>')

    frames = [
        (114, "c-amber", "Frame 0: dfs(idx=0, root)   ch = '.'", "Wildcard: iterate populated children {b, d, m} (skip 23 empty slots)"),
        (172, "c-teal", "Frame 1: dfs(idx=1, 'b')    ch = 'a'", "Literal edge: deterministic O(1) lookup children['a'] -> exists"),
        (230, "c-teal", "Frame 2: dfs(idx=2, 'a')    ch = 'd'", "Literal edge: deterministic O(1) lookup children['d'] -> exists"),
        (288, "c-green", "Frame 3: dfs(idx=3, 'd')    idx == len", "Base case: return node.isEnd == true -> short-circuits 'd' and 'm'!"),
    ]
    for fy, cls, line1, line2 in frames:
        b.append(f'  <rect class="{cls}" x="320" y="{fy}" width="452" height="46" rx="8"/>')
        b.append(f'  <text class="monob" x="334" y="{fy + 19}">{escape(line1)}</text>')
        b.append(f'  <text class="small muted" x="334" y="{fy + 37}">{escape(line2)}</text>')

    for fy in (160, 218, 276):
        b.append(arrow(352, fy, 352, fy + 12, tone="teal"))

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="362" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="387">Pass (index, node) without slicing substrings; any(...) short-circuits as soon as one branch returns true.</text>')

    write_pair(
        "ch13_design_add_and_search_words_trace",
        H,
        "Add and Search Words: Literal Walk vs. Wildcard '.' Branching DFS",
        'Evaluating search(".ad") with populated-edge branching and short-circuit termination',
        b,
    )


def gen_word_squares_trace():
    H = 420
    b = []

    def draw_grid(x0, y0, title, title_tone, rows, highlight_col, lookup_txt, lookup_tone):
        b.append(f'  <text class="monob t-{title_tone}" x="{x0}" y="{y0 - 10}">{escape(title)}</text>')
        cs = 46
        for r in range(4):
            for c in range(4):
                cx, cy = x0 + c * cs, y0 + r * cs
                ch = rows[r][c] if r < len(rows) else "?"
                if r < len(rows) and c == highlight_col:
                    cls = f"c-{lookup_tone}"
                elif r < len(rows):
                    cls = "c-blue" if r == len(rows) - 1 else "c-gray"
                else:
                    cls = "c-gray"
                b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-6}" height="{cs-6}" rx="6"/>')
                b.append(f'  <text class="monob" x="{cx + (cs-6)/2:.0f}" y="{cy + 26}" text-anchor="middle">{ch}</text>')
        b.append(f'  <rect class="c-{lookup_tone}" x="{x0}" y="{y0 + 4*cs + 6}" width="178" height="44" rx="7"/>')
        parts = lookup_txt.split("|")
        b.append(f'  <text class="small" x="{x0 + 10}" y="{y0 + 4*cs + 24}">{escape(parts[0])}</text>')
        b.append(f'  <text class="monob" x="{x0 + 10}" y="{y0 + 4*cs + 41}">{escape(parts[1])}</text>')

    draw_grid(
        34, 110, "1. Depth k = 1", "blue",
        ["ball"], 1,
        'col 1 prefix = "a"|trie("a") -> ["area"]', "amber",
    )
    b.append(arrow(222, 198, 286, 198, tone="amber"))

    draw_grid(
        298, 110, "2. Depth k = 2", "teal",
        ["ball", "area"], 2,
        'col 2 prefix = "le"|trie("le") -> ["lead"]', "teal",
    )
    b.append(arrow(486, 198, 550, 198, tone="teal"))

    draw_grid(
        562, 110, "3. Depth k = 3 -> 4", "green",
        ["ball", "area", "lead", "lady"], 3,
        'col 3 prefix = "lad"|trie("lad") -> ["lady"]', "green",
    )

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="364" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="389">Symmetry invariant square[i][j] == square[j][i]: row k is constrained to words starting with column k.</text>')

    write_pair(
        "ch13_word_squares_trace",
        H,
        "Word Squares: Diagonal Symmetry and Column-to-Prefix Trie Lookup",
        'Pruning candidates for ["ball", "area", "lead", "lady"] using precomputed node.wordIndices',
        b,
    )


def gen_autocomplete_system_trace():
    H = 420
    b = []

    steps = [
        (
            28, "c-blue", "blue", "1. input('i')", 'prefix = "i"',
            [
                "Subtree candidates:",
                "  i love you (5)",
                "  island (3)",
                "  i love leetcode (2)",
                "  ironman (2)",
                "Top 3 (hotness, lex):",
                '  ["i love you",',
                '   "island",',
                '   "i love leetcode"]',
            ],
        ),
        (
            216, "c-teal", "teal", "2. input(' ')", 'prefix = "i "',
            [
                "Advance cursor -> ' '",
                "Subtree narrows to:",
                "  i love you (5)",
                "  i love leetcode (2)",
                "",
                "Top 3 output:",
                '  ["i love you",',
                '   "i love leetcode"]',
            ],
        ),
        (
            404, "c-amber", "amber", "3. input('a')", 'prefix = "i a"',
            [
                "Lookup child 'a':",
                "  edge absent!",
                "cursor = None",
                "",
                "Subtree empty:",
                "  no DFS needed",
                "Output:",
                "  []",
            ],
        ),
        (
            592, "c-green", "green", "4. input('#')", "commit & reset",
            [
                'append("i a", +1)',
                "  creates 'a' node",
                "  isSentence = true",
                "  hotness = 1",
                "Reset session:",
                '  prefix = ""',
                "  cursor = root",
                "Output: []",
            ],
        ),
    ]

    cw, ch = 176, 250
    y0 = 94
    for idx, (x, cls, tone, head, sub, lines) in enumerate(steps):
        b.append(f'  <rect class="{cls}" x="{x}" y="{y0}" width="{cw}" height="{ch}" rx="10"/>')
        b.append(f'  <text class="monob t-{tone}" x="{x + 12}" y="{y0 + 24}">{escape(head)}</text>')
        b.append(f'  <text class="small muted" x="{x + 12}" y="{y0 + 42}">{escape(sub)}</text>')
        b.append(f'  <line class="hair" x1="{x + 10}" y1="{y0 + 52}" x2="{x + cw - 10}" y2="{y0 + 52}"/>')
        ly = y0 + 72
        for line in lines:
            if line:
                lcls = "monob" if line.startswith("Top 3") or line.startswith("Output") or line.startswith("append") else "small"
                b.append(f'  <text class="{lcls}" x="{x + 12}" y="{ly}">{escape(line)}</text>')
            ly += 20
        if idx < len(steps) - 1:
            b.append(arrow(x + cw, y0 + ch / 2, x + cw + 12, y0 + ch / 2, tone=tone))

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="362" width="744" height="40" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="387">Terminal nodes store canonical (isSentence, hotness); \'#\' commits online so future queries surface "i a".</text>')

    write_pair(
        "ch13_design_autocomplete_system_trace",
        H,
        "Design Autocomplete System: Incremental Cursor, Ranking, and '#' Commit",
        'Session state evolution across input(\'i\'), input(\' \'), input(\'a\'), and input(\'#\')',
        b,
    )


def main():
    gen_implement_trie_trace()
    gen_word_break_trace()
    gen_add_search_words_trace()
    gen_word_squares_trace()
    gen_autocomplete_system_trace()
    print("Generated 5 Light + Dark secondary SVG pairs for Chapter 13.")


if __name__ == "__main__":
    main()
