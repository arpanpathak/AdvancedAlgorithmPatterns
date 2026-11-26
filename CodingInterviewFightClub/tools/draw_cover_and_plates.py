#!/usr/bin/env python3
"""Generate publication-grade Swiss-Modernist / Material Design SVG cover
(960x1280) and 18 chapter plates (960x400), paired Light + Dark, for
*Advanced Algorithmic Patterns*.
"""
import math
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_LIGHT = ROOT / "src" / "art"
OUT_DARK = ROOT / "src" / "art" / "dark"
OUT_LIGHT.mkdir(parents=True, exist_ok=True)
OUT_DARK.mkdir(parents=True, exist_ok=True)

W, H = 960, 400

LIGHT = {
    "bg_a": "#F7F9FC",
    "bg_b": "#F5FAF8",
    "bg_c": "#FAF8F3",
    "grid_a": "#E3EAF4",
    "grid_b": "#DDEEE9",
    "grid_c": "#EAE3D7",
    "ink": "#161B26",
    "muted": "#526075",
    "hair": "#D0DAE6",
    "blue": "#1A5FC4",
    "blue_soft": "#DCE9FD",
    "teal": "#0E7168",
    "teal_soft": "#D3EFEA",
    "terra": "#CC5328",
    "terra_soft": "#FBE3DA",
    "ochre": "#B87300",
    "ochre_soft": "#FDF0D1",
    "indigo": "#4F46E5",
    "indigo_soft": "#E5E4FC",
    "surface": "#FFFFFF",
}

DARK = {
    "bg_a": "#101622",
    "bg_b": "#0E171D",
    "bg_c": "#15141E",
    "grid_a": "rgba(226, 232, 240, 0.045)",
    "grid_b": "rgba(137, 216, 211, 0.045)",
    "grid_c": "rgba(200, 182, 255, 0.045)",
    "ink": "#F2F6FC",
    "muted": "#B8C6DA",
    "hair": "rgba(226, 232, 240, 0.18)",
    "blue": "#89B4FA",
    "blue_soft": "rgba(137, 180, 250, 0.14)",
    "teal": "#89D8D3",
    "teal_soft": "rgba(137, 216, 211, 0.14)",
    "terra": "#F3A6B2",
    "terra_soft": "rgba(243, 166, 178, 0.14)",
    "ochre": "#F2C98A",
    "ochre_soft": "rgba(242, 201, 138, 0.14)",
    "indigo": "#C8B6FF",
    "indigo_soft": "rgba(200, 182, 255, 0.14)",
    "surface": "#161E2E",
}


def build_cover(dark: bool) -> str:
    cw, ch = 960, 1280
    if dark:
        sky_top, sky_mid, sky_bot = "#091024", "#132247", "#1F3B6D"
        glow = "#F59E0B"
        ink, muted = "#F8FAFC", "#CBD5E1"
        accent, teal, indigo = "#89B4FA", "#89D8D3", "#C8B6FF"
        card_bg, card_stroke = "#0F172A", "rgba(148,163,184,0.28)"
        grid = "rgba(148,163,184,0.08)"
    else:
        sky_top, sky_mid, sky_bot = "#0F172A", "#1E3A5F", "#2B547E"
        glow = "#F59E0B"
        ink, muted = "#F8FAFC", "#CBD5E1"
        accent, teal, indigo = "#60A5FA", "#5EEAD4", "#A78BFA"
        card_bg, card_stroke = "#0B1220", "rgba(148,163,184,0.32)"
        grid = "rgba(255,255,255,0.06)"

    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cw} {ch}" width="100%" height="100%" role="img" aria-label="Advanced Algorithmic Patterns Front Cover">',
        "  <defs>",
        f'    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="52%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/></linearGradient>',
        f'    <radialGradient id="horizon" cx="50%" cy="56%" r="50%">'
        f'<stop offset="0%" stop-color="{glow}" stop-opacity="0.38"/>'
        f'<stop offset="55%" stop-color="{teal}" stop-opacity="0.12"/>'
        f'<stop offset="100%" stop-color="{sky_top}" stop-opacity="0"/></radialGradient>',
        "  </defs>",
        "  <style>",
        '    .sans { font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, sans-serif; }',
        '    .mono { font-family: "SF Mono", SFMono-Regular, ui-monospace, Menlo, Consolas, monospace; }',
        "  </style>",
        f'  <rect width="{cw}" height="{ch}" rx="20" fill="url(#sky)"/>',
        f'  <rect width="{cw}" height="{ch}" rx="20" fill="url(#horizon)"/>',
    ]

    # Subtle architectural grid
    for gx in range(60, cw, 60):
        p.append(f'  <line x1="{gx}" y1="0" x2="{gx}" y2="{ch}" stroke="{grid}" stroke-width="1"/>')
    for gy in range(60, ch, 60):
        p.append(f'  <line x1="0" y1="{gy}" x2="{cw}" y2="{gy}" stroke="{grid}" stroke-width="1"/>')

    # Top edition bar
    p.append(f'  <text x="80" y="92" class="mono" font-size="18" font-weight="600" letter-spacing="3" fill="{teal}">COMPUTER SCIENCE MONOGRAPH SERIES</text>')
    p.append(f'  <line x1="80" y1="112" x2="880" y2="112" stroke="{card_stroke}" stroke-width="1.5"/>')

    # Open-sky title typography
    p.append(f'  <text x="80" y="218" class="sans" font-size="74" font-weight="800" fill="{ink}" letter-spacing="-1.5">Advanced</text>')
    p.append(f'  <text x="80" y="302" class="sans" font-size="74" font-weight="800" fill="{ink}" letter-spacing="-1.5">Algorithmic</text>')
    p.append(f'  <text x="80" y="386" class="sans" font-size="74" font-weight="800" fill="{accent}" letter-spacing="-1.5">Patterns</text>')
    p.append(f'  <text x="80" y="446" class="sans" font-size="25" font-weight="400" fill="{muted}">Formal Invariants, Asymptotic Proofs, and Verified</text>')
    p.append(f'  <text x="80" y="480" class="sans" font-size="25" font-weight="400" fill="{muted}">Implementations in Kotlin, Java, C++20, Python, and Rust</text>')

    # Faceted complexity-curve mountains in midground
    p.append('  <polygon points="0,790 220,620 420,760 660,560 960,720 960,1280 0,1280" fill="#0B1325" opacity="0.88"/>')
    p.append('  <polygon points="220,620 420,760 320,860 110,820" fill="#1E3A8A" opacity="0.55"/>')
    p.append('  <polygon points="660,560 960,720 820,860 560,760" fill="#0F766E" opacity="0.45"/>')

    # Asymptotic complexity curves
    p.append(f'  <path d="M 80 860 Q 380 845 880 790" fill="none" stroke="{teal}" stroke-width="3" stroke-dasharray="8 6"/>')
    p.append(f'  <path d="M 80 860 C 280 830 520 740 880 540" fill="none" stroke="{accent}" stroke-width="3.5"/>')
    p.append(f'  <path d="M 80 860 C 240 810 420 670 640 500" fill="none" stroke="{indigo}" stroke-width="2.5" opacity="0.85"/>')
    p.append(f'  <text x="795" y="778" class="mono" font-size="16" fill="{teal}">O(log n)</text>')
    p.append(f'  <text x="785" y="532" class="mono" font-size="16" fill="{accent}">O(n log n)</text>')
    p.append(f'  <text x="652" y="505" class="mono" font-size="16" fill="{indigo}">O(n²)</text>')

    # Foreground geometric algorithmic lattice card (DAG + Arena + Tree)
    p.append(f'  <rect x="80" y="610" width="800" height="450" rx="18" fill="{card_bg}" fill-opacity="0.92" stroke="{card_stroke}" stroke-width="1.5"/>')
    p.append(f'  <rect x="80" y="610" width="800" height="44" rx="18" fill="#1E293B" fill-opacity="0.85"/>')
    p.append('  <circle cx="110" cy="632" r="6" fill="#F87171"/>')
    p.append('  <circle cx="132" cy="632" r="6" fill="#FBBF24"/>')
    p.append('  <circle cx="154" cy="632" r="6" fill="#34D399"/>')
    p.append(f'  <text x="184" y="637" class="mono" font-size="14" fill="{muted}">18 CHAPTERS  |  450+ VERIFIED ALGORITHMS  |  ARENA &amp; LEETCODE RUST</text>')

    # Left panel inside card: Balanced Tree / Graph constellation
    nodes = [(200, 715, "r"), (145, 790, "L"), (255, 790, "R"), (118, 865, "1"), (172, 865, "3"), (228, 865, "6"), (282, 865, "9")]
    edges = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]
    for u, v in edges:
        x1, y1, _ = nodes[u]
        x2, y2, _ = nodes[v]
        p.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{accent}" stroke-width="2.2" opacity="0.75"/>')
    for idx, (nx, ny, lbl) in enumerate(nodes):
        fill = teal if idx in (0, 2, 5) else accent
        p.append(f'  <circle cx="{nx}" cy="{ny}" r="18" fill="#0F172A" stroke="{fill}" stroke-width="2.5"/>')
        p.append(f'  <text x="{nx}" y="{ny+5}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{ink}">{lbl}</text>')
    p.append(f'  <text x="200" y="925" text-anchor="middle" class="mono" font-size="13" fill="{muted}">TREES &amp; GRAPHS</text>')

    # Center panel: DP Lattice 4x4
    ox, oy, cell = 370, 700, 48
    for r in range(4):
        for c in range(4):
            cx, cy = ox + c * cell, oy + r * cell
            on_path = (r, c) in {(0, 0), (0, 1), (1, 1), (2, 2), (3, 3)}
            fill = "rgba(137,216,211,0.22)" if on_path else "rgba(137,180,250,0.08)"
            stroke = teal if on_path else card_stroke
            p.append(f'  <rect x="{cx}" y="{cy}" width="42" height="42" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
            val = r + c + (1 if on_path else 0)
            p.append(f'  <text x="{cx+21}" y="{cy+26}" text-anchor="middle" class="mono" font-size="14" fill="{ink}">{val}</text>')
    p.append(f'  <text x="464" y="925" text-anchor="middle" class="mono" font-size="13" fill="{muted}">DP RECURRENCE</text>')

    # Right panel: Contiguous Arena Vec<Node>
    ax, ay = 625, 706
    for i in range(4):
        ry = ay + i * 48
        p.append(f'  <rect x="{ax}" y="{ry}" width="215" height="38" rx="8" fill="rgba(200,182,255,0.12)" stroke="{indigo}" stroke-width="1.4"/>')
        p.append(f'  <text x="{ax+14}" y="{ry+24}" class="mono" font-size="13" fill="{indigo}">[{i}]</text>')
        p.append(f'  <text x="{ax+52}" y="{ry+24}" class="mono" font-size="13" fill="{ink}">val:{(i+1)*10}  next:{i+1 if i<3 else "None"}</text>')
    p.append(f'  <text x="732" y="925" text-anchor="middle" class="mono" font-size="13" fill="{muted}">ARENA RUST Vec&lt;Node&gt;</text>')

    # Language pills inside card footer
    pills = [("Kotlin", "#C8B6FF"), ("Java", "#FDBA74"), ("C++20", "#89B4FA"), ("Python", "#A6E3A1"), ("Rust Arena", "#89D8D3"), ("Rust LeetCode", "#F2C98A")]
    px = 112
    for name, col in pills:
        pw = len(name) * 9 + 26
        p.append(f'  <rect x="{px}" y="978" width="{pw}" height="34" rx="17" fill="{col}" fill-opacity="0.16" stroke="{col}" stroke-width="1.2"/>')
        p.append(f'  <text x="{px + pw/2:.1f}" y="1000" text-anchor="middle" class="mono" font-size="13" font-weight="600" fill="{col}">{escape(name)}</text>')
        px += pw + 14

    # Footer author credit
    p.append(f'  <line x1="80" y1="1140" x2="880" y2="1140" stroke="{card_stroke}" stroke-width="1.5"/>')
    p.append(f'  <text x="80" y="1196" class="sans" font-size="30" font-weight="700" fill="{ink}">ARPAN PATHAK</text>')
    p.append(f'  <text x="880" y="1196" text-anchor="end" class="mono" font-size="18" fill="{muted}">SECOND EDITION  |  FORMAL REFERENCE</text>')
    p.append("</svg>")
    return "\n".join(p)


def plate_shell(num: str, title: str, subtitle: str, bg_key: str, grid_key: str, t: dict, art: list[str]) -> str:
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
        f'shape-rendering="geometricPrecision" text-rendering="geometricPrecision" role="img" aria-label="Chapter {num}: {escape(title)}">',
        "  <style>",
        '    .sans { font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, sans-serif; }',
        '    .mono { font-family: "SF Mono", SFMono-Regular, ui-monospace, Menlo, Consolas, monospace; }',
        "  </style>",
        f'  <rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="14" fill="{t[bg_key]}" stroke="{t["hair"]}" stroke-width="1"/>',
    ]
    for gx in range(40, W, 40):
        p.append(f'  <line x1="{gx}" y1="1" x2="{gx}" y2="{H-1}" stroke="{t[grid_key]}" stroke-width="0.75"/>')
    for gy in range(40, H, 40):
        p.append(f'  <line x1="1" y1="{gy}" x2="{W-1}" y2="{gy}" stroke="{t[grid_key]}" stroke-width="0.75"/>')

    # Left typographic column (x=44..400)
    p.append(f'  <rect x="44" y="42" width="124" height="30" rx="15" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="1.2"/>')
    p.append(f'  <text x="106" y="62" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["blue"]}">CHAPTER {num}</text>')
    # Wrap title cleanly if long
    words = title.split()
    lines, cur = [], ""
    for w in words:
        if len(cur) + len(w) + 1 <= 18:
            cur = (cur + " " + w).strip()
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    ty = 136
    for ln in lines[:3]:
        p.append(f'  <text x="44" y="{ty}" class="sans" font-size="38" font-weight="800" fill="{t["ink"]}" letter-spacing="-0.8">{escape(ln)}</text>')
        ty += 46
    p.append(f'  <line x1="44" y1="{ty + 4}" x2="140" y2="{ty + 4}" stroke="{t["teal"]}" stroke-width="3"/>')
    sub_words, sub_lines, scur = subtitle.split(), [], ""
    for w in sub_words:
        if len(scur) + len(w) + 1 <= 34:
            scur = (scur + " " + w).strip()
        else:
            sub_lines.append(scur)
            scur = w
    if scur:
        sub_lines.append(scur)
    sy = ty + 36
    for sln in sub_lines[:2]:
        p.append(f'  <text x="44" y="{sy}" class="sans" font-size="16" fill="{t["muted"]}">{escape(sln)}</text>')
        sy += 24

    # Right architectural art canvas (x=440..924, y=36..364)
    p.append(f'  <rect x="440" y="36" width="484" height="328" rx="14" fill="{t["surface"]}" stroke="{t["hair"]}" stroke-width="1.2"/>')
    p.extend(art)
    p.append("</svg>")
    return "\n".join(p)


def art_ch01(t):  # Binary Search: monotone predicate F..F | T..T
    a = []
    for i in range(10):
        x = 468 + i * 43
        ok = i >= 6
        fill = t["teal_soft"] if ok else t["terra_soft"]
        col = t["teal"] if ok else t["terra"]
        a.append(f'  <rect x="{x}" y="170" width="38" height="44" rx="7" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
        a.append(f'  <text x="{x+19}" y="198" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{col}">{"T" if ok else "F"}</text>')
    # Bisection arcs
    a.append(f'  <path d="M 487 162 Q 682 70 877 162" fill="none" stroke="{t["blue"]}" stroke-width="2" stroke-dasharray="5 4"/>')
    a.append(f'  <path d="M 682 162 Q 780 104 877 162" fill="none" stroke="{t["teal"]}" stroke-width="2.4"/>')
    a.append(f'  <line x1="726" y1="226" x2="726" y2="270" stroke="{t["teal"]}" stroke-width="2.4"/>')
    a.append(f'  <text x="726" y="294" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["teal"]}">first true: O(log n)</text>')
    a.append(f'  <text x="682" y="74" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">P(mid) halves search space [L, R]</text>')
    return a


def art_ch02(t):  # DP 2D Lattice
    a = []
    ox, oy, s = 510, 82, 54
    path = {(0, 0), (0, 1), (1, 1), (2, 2), (3, 3), (3, 4)}
    for r in range(4):
        for c in range(6):
            x, y = ox + c * s, oy + r * s
            hi = (r, c) in path
            fill = t["teal_soft"] if hi else t["blue_soft"]
            col = t["teal"] if hi else t["hair"]
            a.append(f'  <rect x="{x}" y="{y}" width="44" height="44" rx="8" fill="{fill}" stroke="{col}" stroke-width="1.4"/>')
            a.append(f'  <text x="{x+22}" y="{y+27}" text-anchor="middle" class="mono" font-size="13" fill="{t["ink"]}">{r*2+c}</text>')
    a.append(f'  <text x="682" y="330" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">dp[i][j] = opt(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])</text>')
    return a


def art_ch03(t):  # Arrays & Two Pointers
    a = []
    vals = [1, 3, 4, 6, 8, 11, 14, 19]
    for i, v in enumerate(vals):
        x = 468 + i * 54
        hi = i in (1, 6)
        fill = t["blue_soft"] if i == 1 else (t["teal_soft"] if i == 6 else t["bg_a"])
        col = t["blue"] if i == 1 else (t["teal"] if i == 6 else t["hair"])
        a.append(f'  <rect x="{x}" y="156" width="46" height="52" rx="8" fill="{fill}" stroke="{col}" stroke-width="1.6"/>')
        a.append(f'  <text x="{x+23}" y="188" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{t["ink"]}">{v}</text>')
    a.append(f'  <text x="545" y="138" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["blue"]}">L →</text>')
    a.append(f'  <text x="815" y="138" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["teal"]}">← R</text>')
    a.append(f'  <path d="M 545 224 Q 680 282 815 224" fill="none" stroke="{t["indigo"]}" stroke-width="2.2"/>')
    a.append(f'  <text x="680" y="294" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Monotonic pointer invariant: O(n) single pass</text>')
    return a


def art_ch04(t):  # Linked Lists: Pointer vs Arena
    a = []
    a.append(f'  <text x="472" y="78" class="mono" font-size="13" font-weight="700" fill="{t["terra"]}">Heap Nodes (Box / Pointer)</text>')
    for i in range(4):
        x = 472 + i * 108
        a.append(f'  <rect x="{x}" y="94" width="76" height="42" rx="8" fill="{t["terra_soft"]}" stroke="{t["terra"]}" stroke-width="1.4"/>')
        a.append(f'  <text x="{x+38}" y="120" text-anchor="middle" class="mono" font-size="13" fill="{t["ink"]}">v:{(i+1)*2} | •</text>')
        if i < 3:
            a.append(f'  <line x1="{x+76}" y1="115" x2="{x+108}" y2="115" stroke="{t["terra"]}" stroke-width="2"/>')
    a.append(f'  <text x="472" y="198" class="mono" font-size="13" font-weight="700" fill="{t["teal"]}">Idiomatic Arena (Vec&lt;Node&gt; + Option&lt;usize&gt;)</text>')
    for i in range(4):
        x = 472 + i * 108
        a.append(f'  <rect x="{x}" y="214" width="102" height="58" rx="8" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1.4"/>')
        a.append(f'  <text x="{x+51}" y="238" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{t["teal"]}">idx {i}</text>')
        a.append(f'  <text x="{x+51}" y="259" text-anchor="middle" class="mono" font-size="12" fill="{t["ink"]}">next: {i+1 if i<3 else "None"}</text>')
    a.append(f'  <text x="682" y="322" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Contiguous cache lines, zero Rc&lt;RefCell&gt; overhead</text>')
    return a


def art_ch05(t):  # Trees
    a = []
    pts = [(682, 92, "8"), (582, 174, "4"), (782, 174, "12"), (528, 260, "2"), (636, 260, "6"), (728, 260, "10"), (836, 260, "15")]
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]:
        a.append(f'  <line x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke="{t["blue"]}" stroke-width="2"/>')
    for i, (x, y, lbl) in enumerate(pts):
        col = t["teal"] if i in (0, 2, 5) else t["blue"]
        fill = t["teal_soft"] if i in (0, 2, 5) else t["blue_soft"]
        a.append(f'  <circle cx="{x}" cy="{y}" r="22" fill="{fill}" stroke="{col}" stroke-width="2"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["ink"]}">{lbl}</text>')
    a.append(f'  <text x="682" y="328" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Structural recursion &amp; BST order invariant</text>')
    return a


def art_ch06(t):  # Graphs: BFS frontiers
    a = []
    a.append(f'  <circle cx="682" cy="192" r="118" fill="none" stroke="{t["indigo"]}" stroke-width="1.4" stroke-dasharray="6 5"/>')
    a.append(f'  <circle cx="682" cy="192" r="66" fill="none" stroke="{t["teal"]}" stroke-width="1.4" stroke-dasharray="6 5"/>')
    pts = [(682, 192, "s"), (682, 126, "a"), (744, 214, "b"), (620, 214, "c"), (788, 146, "d"), (576, 146, "e"), (682, 310, "f")]
    for u, v in [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5), (2, 4), (2, 6), (3, 6)]:
        a.append(f'  <line x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke="{t["hair"]}" stroke-width="2"/>')
    for i, (x, y, lbl) in enumerate(pts):
        col = t["terra"] if i == 0 else (t["teal"] if i <= 3 else t["indigo"])
        fill = t["terra_soft"] if i == 0 else (t["teal_soft"] if i <= 3 else t["indigo_soft"])
        a.append(f'  <circle cx="{x}" cy="{y}" r="18" fill="{fill}" stroke="{col}" stroke-width="2"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["ink"]}">{lbl}</text>')
    a.append(f'  <text x="866" y="76" text-anchor="end" class="mono" font-size="12" fill="{t["muted"]}">d = 0, 1, 2</text>')
    return a


def art_ch07(t):  # Heaps: tree + implicit array
    a = []
    pts = [(682, 82, "2"), (602, 148, "5"), (762, 148, "7"), (562, 210, "9"), (642, 210, "11")]
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4)]:
        a.append(f'  <line x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke="{t["ochre"]}" stroke-width="2"/>')
    for i, (x, y, lbl) in enumerate(pts):
        a.append(f'  <circle cx="{x}" cy="{y}" r="20" fill="{t["ochre_soft"]}" stroke="{t["ochre"]}" stroke-width="1.8"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["ink"]}">{lbl}</text>')
    vals = [2, 5, 7, 9, 11]
    for i, v in enumerate(vals):
        x = 542 + i * 56
        a.append(f'  <rect x="{x}" y="268" width="48" height="40" rx="6" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="1.4"/>')
        a.append(f'  <text x="{x+24}" y="293" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["ink"]}">{v}</text>')
        a.append(f'  <text x="{x+24}" y="326" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">[{i}]</text>')
    return a


def art_ch08(t):  # Monotonic Stack histogram
    a = []
    hs = [65, 130, 170, 95, 150, 195, 110]
    for i, h in enumerate(hs):
        x = 490 + i * 56
        y = 285 - h
        in_st = i in (0, 3, 6)
        fill = t["teal_soft"] if in_st else t["blue_soft"]
        col = t["teal"] if in_st else t["blue"]
        a.append(f'  <rect x="{x}" y="{y}" width="42" height="{h}" rx="6" fill="{fill}" stroke="{col}" stroke-width="1.5"/>')
    a.append(f'  <line x1="472" y1="286" x2="892" y2="286" stroke="{t["hair"]}" stroke-width="2"/>')
    a.append(f'  <text x="682" y="328" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Each index pushed &amp; popped at most once: O(n)</text>')
    return a


def art_ch09(t):  # String Matching / KMP failure links
    a = []
    pat = "ABABAC"
    pi = [0, 0, 1, 2, 3, 0]
    for i, ch in enumerate(pat):
        x = 500 + i * 62
        a.append(f'  <rect x="{x}" y="138" width="52" height="52" rx="8" fill="{t["indigo_soft"]}" stroke="{t["indigo"]}" stroke-width="1.5"/>')
        a.append(f'  <text x="{x+26}" y="170" text-anchor="middle" class="mono" font-size="18" font-weight="700" fill="{t["ink"]}">{ch}</text>')
        a.append(f'  <text x="{x+26}" y="214" text-anchor="middle" class="mono" font-size="13" fill="{t["teal"]}">π={pi[i]}</text>')
    a.append(f'  <path d="M 774 130 Q 650 64 588 130" fill="none" stroke="{t["terra"]}" stroke-width="2.2"/>')
    a.append(f'  <text x="682" y="294" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Prefix-function fallback eliminates backtracking</text>')
    return a


def art_ch10(t):  # Hash Tables
    a = []
    keys = ["k₁", "k₂", "k₃"]
    for i, k in enumerate(keys):
        y = 92 + i * 82
        a.append(f'  <rect x="478" y="{y}" width="84" height="44" rx="8" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="1.5"/>')
        a.append(f'  <text x="520" y="{y+27}" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{t["ink"]}">{k}</text>')
    a.append(f'  <rect x="616" y="156" width="84" height="58" rx="10" fill="{t["indigo_soft"]}" stroke="{t["indigo"]}" stroke-width="1.8"/>')
    a.append(f'  <text x="658" y="191" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{t["indigo"]}">h(k)</text>')
    for i in range(4):
        y = 76 + i * 62
        a.append(f'  <rect x="756" y="{y}" width="132" height="44" rx="8" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1.4"/>')
        a.append(f'  <text x="822" y="{y+27}" text-anchor="middle" class="mono" font-size="13" fill="{t["ink"]}">bucket[{i}]</text>')
    for y1, y2 in [(114, 174), (196, 185), (278, 198)]:
        a.append(f'  <line x1="562" y1="{y1}" x2="616" y2="{y2}" stroke="{t["blue"]}" stroke-width="1.8"/>')
    for y1, y2 in [(174, 98), (185, 222), (198, 284)]:
        a.append(f'  <line x1="700" y1="{y1}" x2="756" y2="{y2}" stroke="{t["teal"]}" stroke-width="1.8"/>')
    return a


def art_ch11(t):  # Greedy interval scheduling
    a = []
    bars = [(480, 120, 88, True), (550, 140, 138, False), (620, 130, 188, True), (700, 140, 238, False), (765, 130, 288, True)]
    for x, w, y, sel in bars:
        fill = t["teal_soft"] if sel else t["terra_soft"]
        col = t["teal"] if sel else t["terra"]
        a.append(f'  <rect x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="{fill}" stroke="{col}" stroke-width="1.6"/>')
        a.append(f'  <text x="{x+w/2:.0f}" y="{y+21}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{col}">{"KEEP" if sel else "SKIP"}</text>')
    a.append(f'  <text x="682" y="68" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Earliest-finish-time exchange invariant</text>')
    return a


def art_ch12(t):  # Backtracking state-space tree
    a = []
    pts = [(682, 82), (572, 166), (792, 166), (518, 256), (626, 256), (738, 256), (846, 256)]
    pruned = {2, 4, 5, 6}
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)]:
        dash = ' stroke-dasharray="5 4"' if v in pruned else ""
        col = t["terra"] if v in pruned else t["teal"]
        a.append(f'  <line x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke="{col}" stroke-width="2"{dash}/>')
    for i, (x, y) in enumerate(pts):
        bad = i in pruned
        fill = t["terra_soft"] if bad else t["teal_soft"]
        col = t["terra"] if bad else t["teal"]
        a.append(f'  <circle cx="{x}" cy="{y}" r="18" fill="{fill}" stroke="{col}" stroke-width="2"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{col}">{"×" if bad else "✓"}</text>')
    a.append(f'  <text x="682" y="328" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Constraint pruning collapses exponential branches</text>')
    return a


def art_ch13(t):  # Tries
    a = []
    pts = [(682, 78, "∅"), (602, 152, "c"), (762, 152, "t"), (562, 228, "a"), (642, 228, "o"), (762, 228, "r"), (562, 298, "t*"), (762, 298, "y*")]
    for u, v in [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (3, 6), (5, 7)]:
        a.append(f'  <line x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke="{t["indigo"]}" stroke-width="2"/>')
    for x, y, lbl in pts:
        term = lbl.endswith("*")
        fill = t["teal_soft"] if term else t["indigo_soft"]
        col = t["teal"] if term else t["indigo"]
        a.append(f'  <circle cx="{x}" cy="{y}" r="20" fill="{fill}" stroke="{col}" stroke-width="2"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["ink"]}">{lbl}</text>')
    return a


def art_ch14(t):  # Sorting: partition & merge
    a = []
    a.append(f'  <rect x="492" y="88" width="380" height="44" rx="8" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="1.5"/>')
    a.append(f'  <text x="682" y="116" text-anchor="middle" class="mono" font-size="14" fill="{t["ink"]}">[  &lt; pivot  |  pivot  |  &gt; pivot  ]</text>')
    a.append(f'  <rect x="492" y="174" width="174" height="42" rx="8" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1.5"/>')
    a.append(f'  <rect x="698" y="174" width="174" height="42" rx="8" fill="{t["indigo_soft"]}" stroke="{t["indigo"]}" stroke-width="1.5"/>')
    a.append(f'  <text x="579" y="200" text-anchor="middle" class="mono" font-size="13" fill="{t["ink"]}">Left Partition</text>')
    a.append(f'  <text x="785" y="200" text-anchor="middle" class="mono" font-size="13" fill="{t["ink"]}">Right Partition</text>')
    a.append(f'  <rect x="492" y="260" width="380" height="44" rx="8" fill="{t["ochre_soft"]}" stroke="{t["ochre"]}" stroke-width="1.5"/>')
    a.append(f'  <text x="682" y="288" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["ink"]}">Sorted Order: O(n log n) Lower Bound</text>')
    return a


def art_ch15(t):  # Sliding Window
    a = []
    vals = [2, 1, 5, 3, 6, 4, 8, 2]
    a.append(f'  <rect x="572" y="136" width="218" height="88" rx="12" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="2.2"/>')
    for i, v in enumerate(vals):
        x = 468 + i * 54
        a.append(f'  <rect x="{x}" y="156" width="44" height="48" rx="7" fill="{t["surface"]}" stroke="{t["hair"]}" stroke-width="1.3"/>')
        a.append(f'  <text x="{x+22}" y="186" text-anchor="middle" class="mono" font-size="15" font-weight="700" fill="{t["ink"]}">{v}</text>')
    a.append(f'  <text x="681" y="122" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["teal"]}">Active Window [L .. R]</text>')
    a.append(f'  <text x="681" y="282" text-anchor="middle" class="mono" font-size="13" fill="{t["muted"]}">Expand R, contract L while invariant holds</text>')
    return a


def art_ch16(t):  # Bit Manipulation
    a = []
    bits = "01101000"
    for i, b in enumerate(bits):
        x = 472 + i * 53
        hi = b == "1"
        fill = t["ochre_soft"] if hi else t["bg_a"]
        col = t["ochre"] if hi else t["hair"]
        a.append(f'  <rect x="{x}" y="142" width="46" height="58" rx="8" fill="{fill}" stroke="{col}" stroke-width="1.6"/>')
        a.append(f'  <text x="{x+23}" y="178" text-anchor="middle" class="mono" font-size="20" font-weight="700" fill="{t["ink"]}">{b}</text>')
        a.append(f'  <text x="{x+23}" y="220" text-anchor="middle" class="mono" font-size="11" fill="{t["muted"]}">2^{7-i}</text>')
    a.append(f'  <text x="682" y="286" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["ochre"]}">x &amp; (x - 1) clears lowest set bit in O(1)</text>')
    return a


def art_ch17(t):  # Advanced Graphs: Weighted Shortest Path / MST
    a = []
    pts = [(508, 194, "A"), (628, 102, "B"), (628, 286, "C"), (758, 102, "D"), (758, 286, "E"), (866, 194, "F")]
    edges = [(0, 1, "2", True), (0, 2, "5", False), (1, 3, "3", True), (1, 2, "1", False), (3, 5, "4", True), (2, 4, "2", False), (4, 5, "6", False)]
    for u, v, w, hi in edges:
        x1, y1, _ = pts[u]
        x2, y2, _ = pts[v]
        col = t["teal"] if hi else t["hair"]
        sw = "3" if hi else "1.8"
        a.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{sw}"/>')
        a.append(f'  <text x="{(x1+x2)/2:.0f}" y="{(y1+y2)/2 - 6:.0f}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{col}">{w}</text>')
    for x, y, lbl in pts:
        a.append(f'  <circle cx="{x}" cy="{y}" r="20" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="2"/>')
        a.append(f'  <text x="{x}" y="{y+5}" text-anchor="middle" class="mono" font-size="14" font-weight="700" fill="{t["ink"]}">{lbl}</text>')
    return a


def art_ch18(t):  # Design & Caches: HashMap -> Arena DLL
    a = []
    a.append(f'  <rect x="468" y="88" width="144" height="214" rx="10" fill="{t["blue_soft"]}" stroke="{t["blue"]}" stroke-width="1.6"/>')
    a.append(f'  <text x="540" y="116" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["blue"]}">HashMap&lt;K, idx&gt;</text>')
    for i, row in enumerate(["k=A → 0", "k=B → 2", "k=C → 1"]):
        y = 140 + i * 48
        a.append(f'  <rect x="484" y="{y}" width="112" height="34" rx="6" fill="{t["surface"]}" stroke="{t["hair"]}"/>')
        a.append(f'  <text x="540" y="{y+22}" text-anchor="middle" class="mono" font-size="12" fill="{t["ink"]}">{row}</text>')
    a.append(f'  <rect x="656" y="88" width="240" height="214" rx="10" fill="{t["teal_soft"]}" stroke="{t["teal"]}" stroke-width="1.6"/>')
    a.append(f'  <text x="776" y="116" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{t["teal"]}">Arena Vec&lt;Node&gt; (MRU ↔ LRU)</text>')
    for i, row in enumerate(["[0] A  p:None n:2", "[1] C  p:2   n:None", "[2] B  p:0   n:1"]):
        y = 140 + i * 48
        a.append(f'  <rect x="672" y="{y}" width="208" height="34" rx="6" fill="{t["surface"]}" stroke="{t["hair"]}"/>')
        a.append(f'  <text x="776" y="{y+22}" text-anchor="middle" class="mono" font-size="12" fill="{t["ink"]}">{row}</text>')
    a.append(f'  <line x1="612" y1="194" x2="656" y2="194" stroke="{t["indigo"]}" stroke-width="2.4"/>')
    return a


CHAPTERS = [
    ("01", "Binary Search", "Monotone predicates and logarithmic bisection", "bg_a", "grid_a", art_ch01),
    ("02", "Dynamic Programming", "Optimal substructure and DAG state transitions", "bg_b", "grid_b", art_ch02),
    ("03", "Arrays & Two Pointers", "Contiguous memory invariants and prefix partitions", "bg_c", "grid_c", art_ch03),
    ("04", "Linked Lists", "Pointer manipulation and contiguous arena indexing", "bg_a", "grid_a", art_ch04),
    ("05", "Trees & Hierarchies", "Structural recursion, traversals, and BST bounds", "bg_b", "grid_b", art_ch05),
    ("06", "Graphs & Traversals", "BFS frontiers, DFS timestamps, and topological order", "bg_c", "grid_c", art_ch06),
    ("07", "Heaps & Priority Queues", "Complete binary order and k-way selection", "bg_a", "grid_a", art_ch07),
    ("08", "Stacks & Monotonicity", "Amortized span maintenance and expression parsing", "bg_b", "grid_b", art_ch08),
    ("09", "Strings & Automata", "Prefix functions, rolling hashes, and DP alignment", "bg_c", "grid_c", art_ch09),
    ("10", "Hash Tables", "Expected O(1) indexing and frequency invariants", "bg_a", "grid_a", art_ch10),
    ("11", "Greedy Algorithms", "Matroid choice and exchange-argument proofs", "bg_b", "grid_b", art_ch11),
    ("12", "Backtracking", "State-space search with constraint pruning", "bg_c", "grid_c", art_ch12),
    ("13", "Tries & Prefix Trees", "Shared-prefix automata and lexicographic lookup", "bg_a", "grid_a", art_ch13),
    ("14", "Sorting & Order", "Comparison lower bounds and partition invariants", "bg_b", "grid_b", art_ch14),
    ("15", "Sliding Window", "Amortized window invariants and monotonic deques", "bg_c", "grid_c", art_ch15),
    ("16", "Bit Manipulation", "Word-level parallelism and algebraic masks", "bg_a", "grid_a", art_ch16),
    ("17", "Advanced Graphs", "Shortest paths, spanning trees, and union-find", "bg_b", "grid_b", art_ch17),
    ("18", "Design & Caches", "O(1) data structure synthesis and arena caches", "bg_c", "grid_c", art_ch18),
]


def main():
    (OUT_LIGHT / "cover.svg").write_text(build_cover(False), encoding="utf-8")
    (OUT_DARK / "cover.svg").write_text(build_cover(True), encoding="utf-8")
    for num, title, sub, bg_k, gr_k, fn in CHAPTERS:
        (OUT_LIGHT / f"ch{num}-plate.svg").write_text(
            plate_shell(num, title, sub, bg_k, gr_k, LIGHT, fn(LIGHT)), encoding="utf-8"
        )
        (OUT_DARK / f"ch{num}-plate.svg").write_text(
            plate_shell(num, title, sub, bg_k, gr_k, DARK, fn(DARK)), encoding="utf-8"
        )
    print(f"Generated cover + {len(CHAPTERS)} light/dark chapter plates in {OUT_LIGHT}")


if __name__ == "__main__":
    main()
