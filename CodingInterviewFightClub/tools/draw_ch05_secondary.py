#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 05
(Trees and Binary Search Trees) using tools/figkit.py.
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


def gen_max_path_sum_trace():
    H = 400
    b = []
    # Left panel: Annotated tree with return value vs split candidate
    b.append('  <text class="monob t-blue" x="28" y="92">1. Post-Order Tree: Return (up) vs. Split (global)</text>')
    # Edges
    edges = [
        (185, 134, 115, 204, "w-wire"),
        (185, 134, 265, 204, "w-green"),
        (265, 204, 210, 286, "w-green"),
        (265, 204, 320, 286, "w-green"),
    ]
    for x1, y1, x2, y2, cls in edges:
        w = "2.6" if cls == "w-green" else "1.6"
        b.append(f'  <line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}"/>')

    # Tree nodes (cx, cy, val, cls, badge)
    nodes = [
        (185, 134, "-10", "c-gray", "ret: 25 | split: 34"),
        (115, 204, "9", "c-blue", "ret: 9 | split: 9"),
        (265, 204, "20", "c-green", "ret: 35 | split: 42*"),
        (210, 286, "15", "c-green", "ret: 15"),
        (320, 286, "7", "c-green", "ret: 7"),
    ]
    for cx, cy, val, cls, badge in nodes:
        b.append(f'  <circle class="{cls}" cx="{cx}" cy="{cy}" r="22"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{val}</text>')

    # Node annotations positioned cleanly without overlap
    b.append('  <rect class="c-gray" x="220" y="114" width="142" height="24" rx="5"/>')
    b.append('  <text class="mono" x="291" y="130" text-anchor="middle">ret: 25 | split: 34</text>')

    b.append('  <rect class="c-blue" x="28" y="234" width="128" height="24" rx="5"/>')
    b.append('  <text class="mono" x="92" y="250" text-anchor="middle">ret: 9 | split: 9</text>')

    b.append('  <rect class="c-green" x="296" y="190" width="148" height="26" rx="5"/>')
    b.append('  <text class="monob t-green" x="370" y="207" text-anchor="middle">ret: 35 | split: 42*</text>')

    b.append('  <text class="mono t-green" x="210" y="324" text-anchor="middle">ret: 15</text>')
    b.append('  <text class="mono t-green" x="320" y="324" text-anchor="middle">ret: 7</text>')

    b.append('  <text class="small muted" x="28" y="362">Green path 15 -&gt; 20 -&gt; 7 bends at 20 (sum = 42).</text>')
    b.append('  <text class="small muted" x="28" y="380">Parent -10 receives only the single branch 35 (15 -&gt; 20).</text>')

    # Right panel: Post-order state table
    rx = 460
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Post-Order Evaluation Trace</text>')
    headers = ["Node", "L / R", "Ret", "Split", "ans"]
    cols = [rx, rx + 56, rx + 128, rx + 186, rx + 252]
    b.append(f'  <rect class="c-purple" x="{rx}" y="106" width="312" height="28" rx="6"/>')
    for cx, h in zip(cols, headers):
        b.append(f'  <text class="monob t-purple" x="{cx + 8}" y="125">{h}</text>')

    rows = [
        ("9", "0 / 0", "9", "9", "9", "c-gray"),
        ("15", "0 / 0", "15", "15", "15", "c-gray"),
        ("7", "0 / 0", "7", "7", "15", "c-gray"),
        ("20", "15 / 7", "35", "42", "42*", "c-green"),
        ("-10", "9 / 35", "25", "34", "42*", "c-blue"),
    ]
    for idx, (nd, lr, ret, sp, ans, cls) in enumerate(rows):
        y = 142 + idx * 34
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="312" height="28" rx="5"/>')
        vals = [nd, lr, ret, sp, ans]
        for cx, v in zip(cols, vals):
            b.append(f'  <text class="mono" x="{cx + 8}" y="{y + 19}">{v}</text>')

    # Invariant box
    b.append(f'  <rect class="c-amber" x="{rx}" y="320" width="312" height="60" rx="8"/>')
    b.append(f'  <text class="monob t-amber" x="{rx + 12}" y="342">Dual-State Separation Invariant</text>')
    b.append(f'  <text class="mono muted" x="{rx + 12}" y="362">ret = max(max(L, R) + val, val)</text>')
    write_pair(
        "ch05_binary_tree_maximum_path_sum_trace",
        H,
        "Binary Tree Maximum Path Sum: Post-Order State Trace",
        "Separating the extendable straight-up return value from the bent global candidate",
        b,
    )


def gen_lca_trace():
    H = 400
    b = []
    # Panel 1: Split case (p=5, q=1)
    b.append('  <text class="monob t-blue" x="28" y="92">Case A: Split Subtrees (p = 5, q = 1) -&gt; LCA = 3</text>')
    # Edges
    for x1, y1, x2, y2, cls in [
        (195, 134, 115, 206, "w-green"),
        (195, 134, 275, 206, "w-green"),
        (115, 206, 75, 276, "w-wire"),
        (115, 206, 155, 276, "w-wire"),
        (275, 206, 235, 276, "w-wire"),
        (275, 206, 315, 276, "w-wire"),
    ]:
        w = "2.5" if cls == "w-green" else "1.4"
        dash = ' stroke-dasharray="4 3"' if cls == "w-wire" else ""
        b.append(f'  <line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}"{dash}/>')

    for cx, cy, val, cls in [
        (195, 134, "3", "c-green"),
        (115, 206, "5", "c-blue"),
        (275, 206, "1", "c-blue"),
        (75, 276, "6", "c-gray"),
        (155, 276, "2", "c-gray"),
        (235, 276, "0", "c-gray"),
        (315, 276, "8", "c-gray"),
    ]:
        b.append(f'  <circle class="{cls}" cx="{cx}" cy="{cy}" r="19"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{val}</text>')

    b.append('  <rect class="c-green" x="28" y="314" width="336" height="64" rx="8"/>')
    b.append('  <text class="monob t-green" x="42" y="338">Both children return non-null (L=5, R=1)</text>')
    b.append('  <text class="small muted" x="42" y="360">Nodes 5 and 1 short-circuit; root 3 merges both.</text>')

    # Vertical divider
    b.append('  <line class="hair" x1="396" y1="80" x2="396" y2="380"/>')

    # Panel 2: Ancestor-descendant case (p=5, q=4)
    b.append('  <text class="monob t-purple" x="420" y="92">Case B: Ancestor Case (p = 5, q = 4) -&gt; LCA = 5</text>')
    for x1, y1, x2, y2, cls in [
        (595, 134, 515, 206, "w-purple"),
        (595, 134, 675, 206, "w-red"),
        (515, 206, 475, 276, "w-wire"),
        (515, 206, 555, 276, "w-wire"),
        (675, 206, 635, 276, "w-red"),
        (675, 206, 715, 276, "w-red"),
    ]:
        w = "2.5" if cls == "w-purple" else "1.5"
        dash = ' stroke-dasharray="4 3"' if cls == "w-wire" else ""
        b.append(f'  <line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}"{dash}/>')

    for cx, cy, val, cls in [
        (595, 134, "3", "c-amber"),
        (515, 206, "5", "c-purple"),
        (675, 206, "1", "c-red"),
        (475, 276, "6", "c-gray"),
        (555, 276, "2", "c-gray"),
        (635, 276, "0", "c-red"),
        (715, 276, "8", "c-red"),
    ]:
        b.append(f'  <circle class="{cls}" cx="{cx}" cy="{cy}" r="19"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{val}</text>')

    b.append('  <text class="mono t-purple" x="454" y="210">ret 5</text>')
    b.append('  <text class="mono t-red" x="708" y="210">ret null</text>')

    b.append('  <rect class="c-purple" x="420" y="314" width="352" height="64" rx="8"/>')
    b.append('  <text class="monob t-purple" x="434" y="338">Only left returns non-null (L=5, R=null)</text>')
    b.append('  <text class="small muted" x="434" y="360">5 short-circuits; 4 lies below 5, so 5 propagates up.</text>')

    write_pair(
        "ch05_lowest_common_ancestor_trace",
        H,
        "Lowest Common Ancestor: Split vs. Ancestor Propagation",
        "How single-pass post-order short-circuiting resolves both cases without parent pointers",
        b,
    )


def gen_serialize_deserialize_trace():
    H = 400
    b = []
    # Top row: Pre-order token stream
    b.append('  <text class="monob t-blue" x="28" y="92">1. Pre-Order Token Stream with Null Sentinels (#)</text>')
    tokens = [
        ("1", "c-blue"), ("2", "c-teal"), ("#", "c-gray"), ("#", "c-gray"),
        ("3", "c-purple"), ("4", "c-green"), ("#", "c-gray"), ("#", "c-gray"),
        ("5", "c-amber"), ("#", "c-gray"), ("#", "c-gray"),
    ]
    sx = 28
    for i, (tok, cls) in enumerate(tokens):
        x = sx + i * 68
        b.append(f'  <rect class="{cls}" x="{x}" y="106" width="60" height="38" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + 30}" y="130" text-anchor="middle">{tok}</text>')
        b.append(f'  <text class="small muted" x="{x + 30}" y="160" text-anchor="middle">t[{i}]</text>')

    # Subtree span brackets
    b.append('  <rect class="c-teal" x="96" y="172" width="196" height="22" rx="4"/>')
    b.append('  <text class="mono t-teal" x="194" y="187" text-anchor="middle">Left Subtree of 1: [2,#,#]</text>')
    b.append('  <rect class="c-purple" x="300" y="172" width="468" height="22" rx="4"/>')
    b.append('  <text class="mono t-purple" x="534" y="187" text-anchor="middle">Right Subtree of 1: [3, 4,#,#, 5,#,#]</text>')

    # Bottom left: Reconstructed Tree
    b.append('  <text class="monob t-green" x="28" y="226">2. Unique Binary Tree Reconstruction</text>')
    for x1, y1, x2, y2 in [
        (160, 256, 95, 310),
        (160, 256, 225, 310),
        (225, 310, 180, 362),
        (225, 310, 270, 362),
    ]:
        b.append(f'  <line class="w-wire" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="1.8"/>')

    for cx, cy, val, cls in [
        (160, 256, "1", "c-blue"),
        (95, 310, "2", "c-teal"),
        (225, 310, "3", "c-purple"),
        (180, 362, "4", "c-green"),
        (270, 362, "5", "c-amber"),
    ]:
        b.append(f'  <circle class="{cls}" cx="{cx}" cy="{cy}" r="18"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{val}</text>')

    # Bottom right: Cursor invariant card
    rx = 344
    b.append(f'  <rect class="c-blue" x="{rx}" y="222" width="428" height="156" rx="9"/>')
    b.append(f'  <text class="monob t-blue" x="{rx + 16}" y="248">Prefix-Free Grammar Invariant</text>')
    lines = [
        "Every non-null node emits 1 value + 2 child subtrees.",
        "Every null leaf emits exactly 1 sentinel token (#).",
        "Total tokens = n nodes + (n + 1) sentinels = 2n + 1.",
        "Cursor advances once per token in O(1), yielding O(n) total.",
    ]
    for i, ln in enumerate(lines):
        b.append(f'  <text class="small muted" x="{rx + 16}" y="{274 + i * 24}">{escape(ln)}</text>')

    write_pair(
        "ch05_serialize_and_deserialize_binary_tree_trace",
        H,
        "Binary Tree Serialization: Prefix-Free Sentinel Stream",
        "Null sentinels make pre-order traversal uniquely decodable in a single O(n) pass",
        b,
    )


def gen_construct_preorder_inorder_trace():
    H = 400
    b = []
    # Top arrays: Preorder and Inorder
    b.append('  <text class="monob t-blue" x="28" y="92">1. Preorder Supplies Roots; Inorder Supplies Subtree Partitions</text>')

    pre = [("3", "c-blue"), ("9", "c-teal"), ("20", "c-purple"), ("15", "c-green"), ("7", "c-amber")]
    ino = [("9", "c-teal"), ("3", "c-blue"), ("15", "c-green"), ("20", "c-purple"), ("7", "c-amber")]

    b.append('  <text class="monob muted" x="28" y="132">preorder:</text>')
    for i, (v, cls) in enumerate(pre):
        x = 128 + i * 74
        b.append(f'  <rect class="{cls}" x="{x}" y="108" width="64" height="36" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + 32}" y="131" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x + 32}" y="158" text-anchor="middle">p[{i}]</text>')

    b.append('  <text class="monob muted" x="28" y="198">inorder:</text>')
    for i, (v, cls) in enumerate(ino):
        x = 128 + i * 74
        b.append(f'  <rect class="{cls}" x="{x}" y="174" width="64" height="36" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + 32}" y="197" text-anchor="middle">{v}</text>')
        b.append(f'  <text class="small muted" x="{x + 32}" y="224" text-anchor="middle">in[{i}]</text>')

    # O(1) index map panel
    b.append('  <rect class="c-gray" x="520" y="108" width="252" height="114" rx="8"/>')
    b.append('  <text class="monob t-blue" x="536" y="132">inOrderIndex Map (O(1))</text>')
    b.append('  <text class="mono muted" x="536" y="156">9  -&gt; 0   |  15 -&gt; 2</text>')
    b.append('  <text class="mono muted" x="536" y="178">3  -&gt; 1   |  20 -&gt; 3</text>')
    b.append('  <text class="mono muted" x="536" y="200">7  -&gt; 4</text>')

    # Bottom: Partition ranges
    b.append('  <text class="monob t-purple" x="28" y="260">2. Recursive Slice Invariant at Root = 3 (inIdx = 1)</text>')

    boxes = [
        (28, 276, 224, "c-teal", "Left Subtree: in[0..0]", "1 node (9), pre[1..1]"),
        (268, 276, 160, "c-blue", "Root: 3", "inIdx = 1"),
        (444, 276, 328, "c-purple", "Right Subtree: in[2..4]", "3 nodes (15, 20, 7), pre[2..4]"),
    ]
    for x, y, w, cls, top, bot in boxes:
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="68" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="{y + 28}" text-anchor="middle">{escape(top)}</text>')
        b.append(f'  <text class="small muted" x="{x + w/2:.0f}" y="{y + 50}" text-anchor="middle">{escape(bot)}</text>')

    b.append('  <text class="small muted" x="28" y="372">Hash-map lookup reduces per-node split cost from O(n) linear scan to O(1), lowering total time from O(n^2) to O(n).</text>')

    write_pair(
        "ch05_construct_binary_tree_from_preorder_and_inorder_trace",
        H,
        "Construct Binary Tree: Preorder Cursor and Inorder Partitioning",
        "Combining a global preorder index with an O(1) inorder index map",
        b,
    )


def gen_diameter_trace():
    H = 390
    b = []
    # Left panel: Tree with height(u) and candidate diameter L + R
    b.append('  <text class="monob t-blue" x="28" y="92">1. Edge-Count Heights vs. Turning-Point Diameter</text>')
    for x1, y1, x2, y2, cls in [
        (190, 134, 120, 206, "w-green"),
        (190, 134, 260, 206, "w-green"),
        (120, 206, 75, 286, "w-green"),
        (120, 206, 165, 286, "w-wire"),
    ]:
        w = "2.6" if cls == "w-green" else "1.5"
        b.append(f'  <line class="{cls}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke-width="{w}"/>')

    for cx, cy, val, cls in [
        (190, 134, "1", "c-green"),
        (120, 206, "2", "c-green"),
        (260, 206, "3", "c-green"),
        (75, 286, "4", "c-green"),
        (165, 286, "5", "c-blue"),
    ]:
        b.append(f'  <circle class="{cls}" cx="{cx}" cy="{cy}" r="20"/>')
        b.append(f'  <text class="monob" x="{cx}" y="{cy + 5}" text-anchor="middle">{val}</text>')

    b.append('  <rect class="c-green" x="224" y="118" width="166" height="24" rx="5"/>')
    b.append('  <text class="monob t-green" x="307" y="134" text-anchor="middle">L=2, R=1 -&gt; diam=3*</text>')

    b.append('  <rect class="c-blue" x="28" y="164" width="126" height="24" rx="5"/>')
    b.append('  <text class="mono" x="91" y="180" text-anchor="middle">h=2 | diam=2</text>')

    b.append('  <text class="mono muted" x="260" y="244" text-anchor="middle">h=1</text>')
    b.append('  <text class="mono muted" x="75" y="324" text-anchor="middle">h=1</text>')
    b.append('  <text class="mono muted" x="165" y="324" text-anchor="middle">h=1</text>')
    b.append('  <text class="small muted" x="28" y="362">Longest path 4 -&gt; 2 -&gt; 1 -&gt; 3 spans 3 edges (4 nodes).</text>')

    # Right panel: Post-order state table
    rx = 428
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Bottom-Up Post-Order Trace</text>')
    cols = [rx, rx + 54, rx + 114, rx + 174, rx + 258]
    headers = ["Node", "L", "R", "L + R", "Return h"]
    b.append(f'  <rect class="c-purple" x="{rx}" y="106" width="344" height="28" rx="6"/>')
    for cx, h in zip(cols, headers):
        b.append(f'  <text class="monob t-purple" x="{cx + 8}" y="125">{h}</text>')

    rows = [
        ("4", "0", "0", "0", "1", "c-gray"),
        ("5", "0", "0", "0", "1", "c-gray"),
        ("2", "1", "1", "2", "2", "c-blue"),
        ("3", "0", "0", "0", "1", "c-gray"),
        ("1", "2", "1", "3*", "3", "c-green"),
    ]
    for idx, (nd, l, r, lr, ret, cls) in enumerate(rows):
        y = 142 + idx * 34
        b.append(f'  <rect class="{cls}" x="{rx}" y="{y}" width="344" height="28" rx="5"/>')
        for cx, v in zip(cols, [nd, l, r, lr, ret]):
            b.append(f'  <text class="mono" x="{cx + 8}" y="{y + 19}">{v}</text>')

    b.append(f'  <rect class="c-amber" x="{rx}" y="318" width="344" height="54" rx="8"/>')
    b.append(f'  <text class="monob t-amber" x="{rx + 12}" y="340">Height vs. Diameter Recurrence</text>')
    b.append(f'  <text class="mono muted" x="{rx + 12}" y="359">ans = max(ans, L + R);  return max(L, R) + 1</text>')

    write_pair(
        "ch05_diameter_of_binary_tree_trace",
        H,
        "Diameter of Binary Tree: Post-Order Height and Split Trace",
        "Computing longest edge path at every turning point in a single O(n) traversal",
        b,
    )


def main():
    gen_max_path_sum_trace()
    gen_lca_trace()
    gen_serialize_deserialize_trace()
    gen_construct_preorder_inorder_trace()
    gen_diameter_trace()
    print("Generated 5 secondary Light + Dark SVG pairs for ch05.")


if __name__ == "__main__":
    main()
