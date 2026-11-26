#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 12
(Backtracking) using tools/figkit.py.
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


def gen_n_queens_trace():
    H = 420
    b = []

    # Left panel: Dead-end branch placed = [0, 2, ?, ?]
    b.append('  <text class="monob t-red" x="28" y="92">1. Pruned Branch: Q(0,0), Q(1,2)</text>')
    gx0, gy0, cs = 44, 112, 46
    for r in range(4):
        b.append(f'  <text class="small muted" x="{gx0 - 12}" y="{gy0 + r*cs + 28}" text-anchor="end">r={r}</text>')
        for c in range(4):
            cx, cy = gx0 + c * cs, gy0 + r * cs
            if (r, c) in ((0, 0), (1, 2)):
                cls, label = "c-blue", "Q"
            elif r == 2:
                cls, label = "c-red", "X"
            elif c in (0, 2) or (r - c) in (0, -1) or (r + c) in (0, 3):
                cls, label = "c-amber", "."
            else:
                cls, label = "c-gray", "."
            b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-4}" height="{cs-4}" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + (cs-4)/2:.0f}" y="{cy + 27}" text-anchor="middle">{label}</text>')
    for c in range(4):
        b.append(f'  <text class="small muted" x="{gx0 + c*cs + (cs-4)/2:.0f}" y="{gy0 + 4*cs + 14}" text-anchor="middle">c={c}</text>')
    b.append('  <text class="small t-red" x="44" y="332">Row 2: all 4 columns attacked -&gt; undo</text>')

    # Center panel: Diagonal key invariants
    b.append('  <rect class="c-gray" x="268" y="102" width="234" height="226" rx="10"/>')
    b.append('  <text class="monob t-purple" x="284" y="128">O(1) Attack Invariants</text>')
    b.append('  <text class="small muted" x="284" y="154">Same column:</text>')
    b.append('  <text class="monob t-blue" x="284" y="174">col = c</text>')
    b.append('  <text class="small muted" x="284" y="204">Main diagonal (\\):</text>')
    b.append('  <text class="monob t-teal" x="284" y="224">d1 = row - col  (const)</text>')
    b.append('  <text class="small muted" x="284" y="254">Anti-diagonal (/):</text>')
    b.append('  <text class="monob t-amber" x="284" y="274">d2 = row + col  (const)</text>')
    b.append('  <text class="small muted" x="284" y="308">Check before descending row+1</text>')

    # Right panel: Valid solution placed = [1, 3, 0, 2]
    b.append('  <text class="monob t-green" x="532" y="92">2. Valid Solution: [1, 3, 0, 2]</text>')
    rx0 = 548
    sol = {(0, 1), (1, 3), (2, 0), (3, 2)}
    for r in range(4):
        b.append(f'  <text class="small muted" x="{rx0 - 12}" y="{gy0 + r*cs + 28}" text-anchor="end">r={r}</text>')
        for c in range(4):
            cx, cy = rx0 + c * cs, gy0 + r * cs
            if (r, c) in sol:
                cls, label = "c-green", "Q"
            else:
                cls, label = "c-gray", "."
            b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-4}" height="{cs-4}" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + (cs-4)/2:.0f}" y="{cy + 27}" text-anchor="middle">{label}</text>')
    for c in range(4):
        b.append(f'  <text class="small muted" x="{rx0 + c*cs + (cs-4)/2:.0f}" y="{gy0 + 4*cs + 14}" text-anchor="middle">c={c}</text>')
    b.append('  <text class="small t-green" x="548" y="332">d1={-1,-2,2,1}, d2={1,4,2,5}</text>')

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="356" width="744" height="44" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="383">Row-by-row recursion guarantees unique rows; distinct c, r-c, and r+c prune conflicts at earliest row.</text>')

    write_pair(
        "ch12_n_queens_trace",
        H,
        "N-Queens (n = 4): Diagonal Invariants and Early Row Pruning",
        "Comparing a dead-end partial placement against a complete conflict-free configuration",
        b,
    )


def gen_generate_parentheses_trace():
    H = 420
    b = []

    b.append('  <text class="monob t-blue" x="28" y="92">Prefix-Balance State Space for n = 2  (State = open_rem, close_rem)</text>')

    # Tree nodes: (x, y, text, sub, cls)
    nodes = {
        "root": (390, 114, '""', "(2, 2)", "c-blue"),
        "o": (250, 182, '"("', "(1, 2)", "c-teal"),
        "bad0": (560, 182, '")"', "PRUNED", "c-red"),
        "oo": (140, 250, '"(("', "(0, 2)", "c-teal"),
        "oc": (350, 250, '"()"', "(1, 1)", "c-teal"),
        "ooc": (140, 316, '"(())"', "(0, 0)", "c-green"),
        "oco": (310, 316, '"()()"', "(0, 0)", "c-green"),
        "occ": (480, 316, '"())"', "PRUNED", "c-red"),
    }

    edges = [
        ("root", "o", "open > 0", "teal", False),
        ("root", "bad0", "close <= open", "red", True),
        ("o", "oo", "+ '('", "teal", False),
        ("o", "oc", "+ ')'", "teal", False),
        ("oo", "ooc", "+ ')' + ')'", "green", False),
        ("oc", "oco", "+ '(' + ')'", "green", False),
        ("oc", "occ", "close <= open", "red", True),
    ]

    nw, nh = 114, 42
    for u, v, lbl, tone, dash in edges:
        x1, y1 = nodes[u][0], nodes[u][1] + nh
        x2, y2 = nodes[v][0], nodes[v][1]
        b.append(arrow(x1, y1, x2, y2, tone=tone, dash=dash))
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        offset = -10 if x2 < x1 else 10
        anchor = "end" if x2 < x1 else "start"
        b.append(f'  <text class="small t-{tone}" x="{mx + offset:.0f}" y="{my + 2:.0f}" text-anchor="{anchor}">{escape(lbl)}</text>')

    for _, (cx, y, txt, sub, cls) in nodes.items():
        b.append(f'  <rect class="{cls}" x="{cx - nw/2:.0f}" y="{y}" width="{nw}" height="{nh}" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{y + 18}" text-anchor="middle">{escape(txt)}</text>')
        b.append(f'  <text class="small muted" x="{cx}" y="{y + 34}" text-anchor="middle">{escape(sub)}</text>')

    # Right summary card
    b.append('  <rect class="c-gray" x="568" y="246" width="204" height="104" rx="8"/>')
    b.append('  <text class="monob t-purple" x="582" y="270">Catalan Pruning</text>')
    b.append('  <text class="small muted" x="582" y="294">4^n raw strings (n=8: 65,536)</text>')
    b.append('  <text class="small muted" x="582" y="314">C_n valid paths (n=8: 1,430)</text>')
    b.append('  <text class="small t-green" x="582" y="336">Zero invalid leaves visited</text>')

    b.append('  <rect class="c-gray" x="28" y="368" width="744" height="36" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="391">Guard close &gt; open enforces placed_close &lt; placed_open at every prefix; red branches never recurse.</text>')

    write_pair(
        "ch12_generate_parentheses_trace",
        H,
        "Generate Parentheses: Catalan Balance-Barrier Pruning Tree",
        "Enforcing open > 0 and close > open eliminates every unbalanced prefix before recursion",
        b,
    )


def gen_sudoku_solver_trace():
    H = 420
    b = []

    # Left panel: 3x3 box 0 state before and after backtrack
    b.append('  <text class="monob t-blue" x="28" y="92">1. Local Trial at (0, 2) in Box (0, 0)</text>')
    gx0, gy0, cs = 40, 110, 56
    box_vals = [
        [("5", "c-gray"), ("3", "c-gray"), ("1?", "c-amber")],
        [("6", "c-gray"), (".", "c-gray"), (".", "c-gray")],
        [("X", "c-red"), ("9", "c-gray"), ("8", "c-gray")],
    ]
    for r in range(3):
        for c in range(3):
            val, cls = box_vals[r][c]
            cx, cy = gx0 + c * cs, gy0 + r * cs
            b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-6}" height="{cs-6}" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + (cs-6)/2:.0f}" y="{cy + 31}" text-anchor="middle">{val}</text>')
    b.append('  <text class="small t-amber" x="40" y="298">Try ch = \'1\' at (0,2): locally valid</text>')
    b.append('  <text class="small t-red" x="40" y="318">Deeper cell hits dead end -&gt; false</text>')

    # Middle panel: Box indexing formula
    b.append('  <rect class="c-gray" x="242" y="106" width="276" height="224" rx="10"/>')
    b.append('  <text class="monob t-purple" x="258" y="132">Single-Loop Constraint Check</text>')
    b.append('  <text class="small muted" x="258" y="158">For i in 0..8 (checks 27 peers):</text>')
    b.append('  <text class="monob t-blue" x="258" y="182">Row:  board[row][i] == ch</text>')
    b.append('  <text class="monob t-teal" x="258" y="206">Col:  board[i][col] == ch</text>')
    b.append('  <text class="monob t-amber" x="258" y="230">Box:  br = 3*(row/3) + i/3</text>')
    b.append('  <text class="monob t-amber" x="258" y="250">      bc = 3*(col/3) + i%3</text>')
    b.append('  <line class="hair" x1="258" y1="266" x2="502" y2="266"/>')
    b.append('  <text class="small t-green" x="258" y="290">Success path: return true (keep)</text>')
    b.append('  <text class="small t-red" x="258" y="312">Failure path: board[r][c] = \'.\'</text>')

    # Right panel: Rollback & next candidate
    b.append('  <text class="monob t-green" x="556" y="92">2. Rollback &amp; Next Candidate</text>')
    rx0 = 568
    box_vals2 = [
        [("5", "c-gray"), ("3", "c-gray"), ("4", "c-green")],
        [("6", "c-gray"), ("7", "c-teal"), ("2", "c-teal")],
        [("1", "c-teal"), ("9", "c-gray"), ("8", "c-gray")],
    ]
    for r in range(3):
        for c in range(3):
            val, cls = box_vals2[r][c]
            cx, cy = rx0 + c * cs, gy0 + r * cs
            b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-6}" height="{cs-6}" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + (cs-6)/2:.0f}" y="{cy + 31}" text-anchor="middle">{val}</text>')
    b.append('  <text class="small t-green" x="568" y="298">Undo (0,2) = \'.\', advance to \'4\'</text>')
    b.append('  <text class="small muted" x="568" y="318">return true unwinds without undo</text>')

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="356" width="744" height="44" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="383">Asymmetric undo contract: failure clears board[row][col] = \'.\', whereas true preserves the solved grid.</text>')

    write_pair(
        "ch12_sudoku_solver_trace",
        H,
        "Sudoku Solver: 3x3 Box Indexing and Dead-End State Restoration",
        "Local validity does not guarantee global solvability; failed subtrees restore '.' before advancing",
        b,
    )


def gen_next_permutation_trace():
    H = 420
    b = []

    def draw_arr(y, label, vals, tones, note):
        b.append(f'  <text class="monob" x="28" y="{y + 24}">{escape(label)}</text>')
        x0, cw = 186, 62
        for idx, (v, t) in enumerate(zip(vals, tones)):
            cx = x0 + idx * cw
            b.append(f'  <rect class="c-{t}" x="{cx}" y="{y}" width="{cw-8}" height="36" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + (cw-8)/2:.0f}" y="{y + 23}" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="514" y="{y + 23}">{escape(note)}</text>')

    # Index ruler
    for idx in range(5):
        cx = 186 + idx * 62 + 27
        b.append(f'  <text class="small muted" x="{cx}" y="94" text-anchor="middle">i = {idx}</text>')

    draw_arr(104, "1. Find Pivot", [1, 3, 5, 4, 2], ["gray", "amber", "blue", "blue", "blue"], "Rightmost ascent: 3 < 5 (pivot = 1)")
    draw_arr(174, "2. Find Swap", [1, 3, 5, 4, 2], ["gray", "amber", "blue", "teal", "blue"], "Smallest > 3 in suffix: 4 (idx = 3)")
    draw_arr(244, "3. After Swap", [1, 4, 5, 3, 2], ["gray", "green", "purple", "purple", "purple"], "Suffix [5, 3, 2] stays non-increasing")
    draw_arr(314, "4. Reverse", [1, 4, 2, 3, 5], ["gray", "green", "green", "green", "green"], "Reverse suffix -> minimal [2, 3, 5]")

    # Arrows between rows
    b.append(arrow(186 + 1 * 62 + 27, 210, 186 + 3 * 62 + 27, 244, tone="teal"))
    b.append(arrow(186 + 3 * 62 + 27, 210, 186 + 1 * 62 + 27, 244, tone="amber"))
    b.append(arrow(186 + 3 * 62 + 27, 280, 186 + 3 * 62 + 27, 314, tone="purple"))

    b.append('  <rect class="c-gray" x="28" y="368" width="744" height="36" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="391">O(n) time, O(1) space: reversing the non-increasing suffix sorts it in linear time without O(n log n) sort.</text>')

    write_pair(
        "ch12_next_permutation_trace",
        H,
        "Next Permutation (Narayana-Pandita): Pivot, Swap, and Suffix Reversal",
        "Advancing [1, 3, 5, 4, 2] to its immediate lexicographic successor [1, 4, 2, 3, 5]",
        b,
    )


def gen_word_search_ii_trace():
    H = 420
    b = []

    # Left panel: 4x4 grid with active path o -> a -> t -> h
    b.append('  <text class="monob t-blue" x="28" y="92">1. Grid DFS with In-Place \'#\' Sentinel</text>')
    grid = [
        ["o", "a", "a", "n"],
        ["e", "t", "a", "e"],
        ["i", "h", "k", "r"],
        ["i", "f", "l", "v"],
    ]
    path_cells = {(0, 0): "c-green", (0, 1): "c-green", (1, 1): "c-green", (2, 1): "c-green", (1, 0): "c-teal", (1, 2): "c-teal"}
    gx0, gy0, cs = 40, 112, 50
    for r in range(4):
        for c in range(4):
            cx, cy = gx0 + c * cs, gy0 + r * cs
            cls = path_cells.get((r, c), "c-gray")
            b.append(f'  <rect class="{cls}" x="{cx}" y="{cy}" width="{cs-6}" height="{cs-6}" rx="7"/>')
            b.append(f'  <text class="monob" x="{cx + (cs-6)/2:.0f}" y="{cy + 28}" text-anchor="middle">{grid[r][c]}</text>')
    # Path arrows for o -> a -> t -> h
    b.append(arrow(gx0 + 44, gy0 + 22, gx0 + 50, gy0 + 22, tone="green"))
    b.append(arrow(gx0 + 72, gy0 + 44, gx0 + 72, gy0 + 50, tone="green"))
    b.append(arrow(gx0 + 72, gy0 + 94, gx0 + 72, gy0 + 100, tone="green"))
    b.append('  <text class="small t-green" x="40" y="330">Green: "oath" matched &amp; restored</text>')

    # Right panel: Trie lockstep transitions
    b.append('  <text class="monob t-purple" x="300" y="92">2. Lockstep Trie Pointer &amp; Deduplication</text>')
    tnodes = [
        (370, 114, "root", "c-gray"),
        (330, 178, "'o'", "c-green"),
        (330, 238, "'a'", "c-green"),
        (330, 298, "'t' -> 'h'*", "c-green"),
        (510, 178, "'e'", "c-teal"),
        (510, 238, "'a' -> 't'*", "c-teal"),
        (670, 178, "'r'", "c-red"),
        (670, 238, "no 'a' adj", "c-red"),
    ]
    for x, y, txt, cls in tnodes:
        w = 96 if len(txt) > 5 else 72
        b.append(f'  <rect class="{cls}" x="{x - w/2:.0f}" y="{y}" width="{w}" height="34" rx="7"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y + 22}" text-anchor="middle">{escape(txt)}</text>')

    b.append(arrow(356, 148, 336, 178, tone="green"))
    b.append(arrow(330, 212, 330, 238, tone="green"))
    b.append(arrow(330, 272, 330, 298, tone="green"))
    b.append(arrow(390, 148, 494, 178, tone="teal"))
    b.append(arrow(510, 212, 510, 238, tone="teal"))
    b.append(arrow(406, 142, 650, 178, tone="red", dash=True))
    b.append(arrow(670, 212, 670, 238, tone="red", dash=True))

    b.append('  <rect class="c-amber" x="456" y="294" width="316" height="44" rx="8"/>')
    b.append('  <text class="small" x="470" y="313">On match: append word, set isWord = false</text>')
    b.append('  <text class="small muted" x="470" y="330">Prevents duplicate hits without an output HashSet</text>')

    # Bottom strip
    b.append('  <rect class="c-gray" x="28" y="358" width="744" height="44" rx="8"/>')
    b.append('  <text class="mono muted" x="44" y="385">Shared dictionary prefixes walk the board once; missing Trie edges prune infeasible cells in O(1).</text>')

    write_pair(
        "ch12_word_search_ii_trace",
        H,
        "Word Search II: Lockstep Trie-Pruned Grid DFS",
        'Simultaneous prefix matching for ["oath", "pea", "eat", "rain"] with in-place cell marking',
        b,
    )


def main():
    gen_n_queens_trace()
    gen_generate_parentheses_trace()
    gen_sudoku_solver_trace()
    gen_next_permutation_trace()
    gen_word_search_ii_trace()
    print("Generated 5 Light + Dark secondary SVG pairs for Chapter 12.")


if __name__ == "__main__":
    main()
