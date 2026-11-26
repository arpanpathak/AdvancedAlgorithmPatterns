#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 04
(Linked Lists) using tools/figkit.py.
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


def gen_reverse_linked_list_trace():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Three-Pointer Partition Invariant: [Reversed Prefix]  |  [Unreversed Suffix]</text>')
    headers = [("Iter", 42), ("prev", 102), ("cur", 172), ("saved next", 242), ("Reversed Prefix", 365), ("Unreversed Suffix", 580)]
    b.append('  <rect class="c-gray" x="28" y="104" width="744" height="30" rx="6"/>')
    for text, x in headers:
        b.append(f'  <text class="monob" x="{x}" y="124">{escape(text)}</text>')

    rows = [
        ("init", "null", "1", "—", "null", "1 -> 2 -> 3 -> null"),
        ("1", "1", "2", "2", "1 -> null", "2 -> 3 -> null"),
        ("2", "2", "3", "3", "2 -> 1 -> null", "3 -> null"),
        ("3", "3", "null", "null", "3 -> 2 -> 1 -> null", "null (loop exit)"),
    ]
    # Note: avoid em-dash in SVG too, use "-"
    rows[0] = ("init", "null", "1", "-", "null", "1 -> 2 -> 3 -> null")

    y = 140
    for idx, r in enumerate(rows):
        cls = "c-green" if idx == 3 else ("c-blue" if idx == 0 else "c-teal")
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="32" rx="5"/>')
        for val, (_, x) in zip(r, headers):
            b.append(f'  <text class="mono" x="{x}" y="{y + 21}">{escape(val)}</text>')
        y += 38

    b.append('  <rect class="c-purple" x="28" y="298" width="744" height="62" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="321">Four-Line Atomic Transition:  next = cur.next;  cur.next = prev;  prev = cur;  cur = next</text>')
    b.append('  <text class="mono muted" x="44" y="343">Saving cur.next before overwriting preserves reachability of the suffix; O(n) time, O(1) space.</text>')
    write_pair(
        "ch04_reverse_linked_list_trace",
        H,
        "Reverse Linked List: Three-Pointer State Progression",
        "Each iteration moves one node from the unreversed suffix head onto the reversed prefix head",
        b,
    )


def gen_linked_list_cycle_ii_proof():
    H = 390
    b = []
    # Top schematic: stem of length a, cycle of length L = b + c
    b.append('  <text class="monob t-blue" x="28" y="92">Cycle Geometry: Stem Length a, Entry Offset b, Remainder c = L - b</text>')

    # Stem boxes
    b.append('  <rect class="c-blue" x="34" y="114" width="94" height="44" rx="8"/>')
    b.append('  <text class="monob" x="81" y="134" text-anchor="middle">head</text>')
    b.append('  <text class="small muted" x="81" y="150" text-anchor="middle">dist 0</text>')

    b.append('  <line class="w-blue" x1="128" y1="136" x2="222" y2="136" stroke-width="2.2"/>')
    b.append('  <polygon points="222,136 213,131 215,136 213,141" class="a-blue"/>')
    b.append('  <text class="monob t-blue" x="175" y="126" text-anchor="middle">a steps</text>')

    b.append('  <rect class="c-green" x="224" y="114" width="128" height="44" rx="8"/>')
    b.append('  <text class="monob" x="288" y="134" text-anchor="middle">Cycle Entry</text>')
    b.append('  <text class="small muted" x="288" y="150" text-anchor="middle">dist a</text>')

    b.append('  <line class="w-teal" x1="352" y1="136" x2="466" y2="136" stroke-width="2.2"/>')
    b.append('  <polygon points="466,136 457,131 459,136 457,141" class="a-teal"/>')
    b.append('  <text class="monob t-teal" x="409" y="126" text-anchor="middle">b steps</text>')

    b.append('  <rect class="c-amber" x="468" y="114" width="150" height="44" rx="8"/>')
    b.append('  <text class="monob" x="543" y="134" text-anchor="middle">Phase 1 Meeting</text>')
    b.append('  <text class="small muted" x="543" y="150" text-anchor="middle">slow = fast</text>')

    # Loop-back arc from Meeting back to Entry
    b.append('  <path d="M 543,158 C 543,210 288,210 288,162" class="w-purple" stroke-width="2.2"/>')
    b.append('  <polygon points="288,158 283,167 288,165 293,167" class="a-purple"/>')
    b.append('  <text class="monob t-purple" x="416" y="206" text-anchor="middle">c = L - b steps back to Entry</text>')

    # Phase 1 and Phase 2 algebraic derivation cards
    b.append('  <rect class="c-gray" x="28" y="226" width="362" height="136" rx="9"/>')
    b.append('  <text class="monob t-blue" x="44" y="250">Phase 1: Collision Congruence</text>')
    b.append('  <text class="mono muted" x="44" y="274">slow distance  = a + b</text>')
    b.append('  <text class="mono muted" x="44" y="296">fast distance  = 2(a + b) = a + q*L + b</text>')
    b.append('  <text class="monob" x="44" y="320">Cancel (a + b):  a + b = q*L</text>')
    b.append('  <text class="monob t-purple" x="44" y="344">Therefore:  a = (q - 1)*L + (L - b)</text>')

    b.append('  <rect class="c-teal" x="410" y="226" width="362" height="136" rx="9"/>')
    b.append('  <text class="monob t-teal" x="426" y="250">Phase 2: Lockstep Convergence</text>')
    b.append('  <text class="mono muted" x="426" y="274">entry starts at head  -> walks a steps</text>')
    b.append('  <text class="mono muted" x="426" y="296">slow starts at meet   -> walks a steps</text>')
    b.append('  <text class="mono muted" x="426" y="318">After (L - b) steps slow reaches Entry,</text>')
    b.append('  <text class="monob t-green" x="426" y="342">plus (q - 1) full laps -> meet at Entry</text>')

    write_pair(
        "ch04_linked_list_cycle_ii_proof",
        H,
        "Linked List Cycle II: Floyd Congruence and Phase 2 Convergence",
        "Equating tortoise and hare path lengths proves a = (q - 1)L + (L - b)",
        b,
    )


def gen_merge_two_sorted_lists_trace():
    H = 390
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Splicing State Trace: list1 = [1, 2, 4],  list2 = [1, 3, 4]</text>')
    headers = [("Step", 40), ("Head a", 104), ("Head b", 184), ("Comparison", 268), ("Appended Chain (dummy.next)", 420)]
    b.append('  <rect class="c-gray" x="28" y="104" width="744" height="30" rx="6"/>')
    for text, x in headers:
        b.append(f'  <text class="monob" x="{x}" y="124">{escape(text)}</text>')

    rows = [
        ("1", "1 (L1)", "1 (L2)", "1 <= 1 -> L1", "1"),
        ("2", "2 (L1)", "1 (L2)", "2 > 1  -> L2", "1 -> 1"),
        ("3", "2 (L1)", "3 (L2)", "2 <= 3 -> L1", "1 -> 1 -> 2"),
        ("4", "4 (L1)", "3 (L2)", "4 > 3  -> L2", "1 -> 1 -> 2 -> 3"),
        ("5", "4 (L1)", "4 (L2)", "4 <= 4 -> L1", "1 -> 1 -> 2 -> 3 -> 4"),
        ("end", "null", "4 (L2)", "tail.next = b", "1 -> 1 -> 2 -> 3 -> 4 -> 4"),
    ]
    y = 140
    for idx, r in enumerate(rows):
        cls = "c-green" if idx == 5 else ("c-blue" if "L1" in r[3] else "c-teal")
        b.append(f'  <rect class="{cls}" x="28" y="{y}" width="744" height="29" rx="5"/>')
        for val, (_, x) in zip(r, headers):
            b.append(f'  <text class="mono" x="{x}" y="{y + 19}">{escape(val)}</text>')
        y += 33

    b.append('  <rect class="c-purple" x="28" y="342" width="744" height="36" rx="8"/>')
    b.append('  <text class="monob t-purple" x="44" y="365">Zero node allocations: only existing next pointers rewire; residual suffix attaches in O(1).</text>')
    write_pair(
        "ch04_merge_two_sorted_lists_trace",
        H,
        "Merge Two Sorted Lists: Sentinel-Head Splicing Trace",
        "Each comparison advances one head in O(1) until one list exhausts and the remainder attaches directly",
        b,
    )


def gen_copy_list_with_random_pointer_phases():
    H = 390
    b = []
    # Left panel: Two-Pass Hash Map
    b.append('  <rect class="c-blue" x="28" y="88" width="362" height="218" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="114">Strategy A: Two-Pass Node Map (O(n) Space)</text>')
    b.append('  <text class="monob" x="44" y="142">Pass 1: Allocate all clones</text>')
    b.append('  <text class="mono muted" x="44" y="162">map[orig_i] = new Node(orig_i.val)</text>')
    b.append('  <text class="monob" x="44" y="196">Pass 2: Wire next and random</text>')
    b.append('  <text class="mono muted" x="44" y="216">map[c].next   = map[c.next]</text>')
    b.append('  <text class="mono muted" x="44" y="236">map[c].random = map[c.random]</text>')
    b.append('  <text class="small muted" x="44" y="268">Forward random targets already exist in map.</text>')
    b.append('  <text class="small muted" x="44" y="286">Input list stays strictly read-only.</text>')

    # Right panel: Interleaved O(1) space
    b.append('  <rect class="c-teal" x="410" y="88" width="362" height="218" rx="10"/>')
    b.append('  <text class="monob t-teal" x="426" y="114">Strategy B: Interleaved Clones (O(1) Space)</text>')
    b.append('  <text class="monob" x="426" y="142">1. Weave: A -&gt; A\' -&gt; B -&gt; B\' -&gt; C -&gt; C\'</text>')
    b.append('  <text class="mono muted" x="426" y="162">A.next stores A\' directly (implicit map)</text>')
    b.append('  <text class="monob" x="426" y="196">2. Copy random pointers</text>')
    b.append('  <text class="mono muted" x="426" y="216">A\'.random = A.random.next</text>')
    b.append('  <text class="monob" x="426" y="250">3. Unweave into A-&gt;B-&gt;C and A\'-&gt;B\'-&gt;C\'</text>')
    b.append('  <text class="small muted" x="426" y="286">Eliminates map; temporarily mutates input.</text>')

    # Bottom takeaway
    b.append('  <rect class="c-purple" x="28" y="322" width="744" height="52" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="344">Core Invariant: Both strategies establish a bijection f(orig) = clone before wiring edges.</text>')
    b.append('  <text class="mono muted" x="44" y="363">Without pre-allocating targets, a forward random pointer references a clone that does not exist.</text>')
    write_pair(
        "ch04_copy_list_with_random_pointer_phases",
        H,
        "Copy List With Random Pointer: Explicit Map vs. Interleaved Bijection",
        "Why allocation must precede edge wiring whenever arbitrary forward random pointers are present",
        b,
    )


def gen_reverse_nodes_in_k_groups_stitch():
    H = 390
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Block Reversal Anatomy (k = 3 on [1, 2, 3, 4, 5])</text>')

    # Stage 1: Probe
    b.append('  <rect class="c-gray" x="28" y="106" width="744" height="72" rx="8"/>')
    b.append('  <text class="monob t-blue" x="44" y="128">Phase 1 (Probe k steps): start = dummy, end advances 3 hops to node 3; save nextGroupStart = 4</text>')
    nodes1 = [("dummy", "c-gray"), ("1", "c-blue"), ("2", "c-blue"), ("3", "c-amber"), ("4", "c-teal"), ("5", "c-teal")]
    for i, (lbl, cls) in enumerate(nodes1):
        x = 46 + i * 118
        b.append(f'  <rect class="{cls}" x="{x}" y="138" width="84" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + 42}" y="158" text-anchor="middle">{lbl}</text>')
        if i < len(nodes1) - 1:
            b.append(f'  <line class="w-wire" x1="{x + 84}" y1="153" x2="{x + 116}" y2="153" stroke-width="1.8"/>')
            b.append(f'  <polygon points="{x+116},153 {x+109},149 {x+111},153 {x+109},157" class="a-wire"/>')

    # Stage 2: Reverse & Stitch
    b.append('  <rect class="c-gray" x="28" y="192" width="744" height="72" rx="8"/>')
    b.append('  <text class="monob t-green" x="44" y="214">Phase 2 (Reverse &amp; Stitch): start.next = newStart (3);  newEnd (1).next = nextGroupStart (4)</text>')
    nodes2 = [("dummy", "c-gray"), ("3*", "c-green"), ("2*", "c-green"), ("1*", "c-green"), ("4", "c-teal"), ("5", "c-teal")]
    for i, (lbl, cls) in enumerate(nodes2):
        x = 46 + i * 118
        b.append(f'  <rect class="{cls}" x="{x}" y="224" width="84" height="30" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + 42}" y="244" text-anchor="middle">{lbl}</text>')
        if i < len(nodes2) - 1:
            b.append(f'  <line class="w-green" x1="{x + 84}" y1="239" x2="{x + 116}" y2="239" stroke-width="1.8"/>')
            b.append(f'  <polygon points="{x+116},239 {x+109},235 {x+111},239 {x+109},243" class="a-green"/>')

    # Stage 3: Next probe fails
    b.append('  <rect class="c-purple" x="28" y="278" width="744" height="90" rx="9"/>')
    b.append('  <text class="monob t-purple" x="44" y="302">Phase 3 (Advance &amp; Trailing Guard): start = end = newEnd (node 1)</text>')
    b.append('  <text class="mono muted" x="44" y="326">Probe 3 steps from node 1: hop 1 -&gt; 4, hop 2 -&gt; 5, hop 3 -&gt; null  (fewer than k nodes remain)</text>')
    b.append('  <text class="monob t-amber" x="44" y="350">Immediate return dummy.next: tail [4 -&gt; 5] stays untouched with zero rollback work.</text>')
    write_pair(
        "ch04_reverse_nodes_in_k_groups_stitch",
        H,
        "Reverse Nodes in k-Groups: Lookahead Probe and Boundary Stitching",
        "Probing k nodes before mutating pointers prevents partial reversal on the trailing group",
        b,
    )


if __name__ == "__main__":
    gen_reverse_linked_list_trace()
    gen_linked_list_cycle_ii_proof()
    gen_merge_two_sorted_lists_trace()
    gen_copy_list_with_random_pointer_phases()
    gen_reverse_nodes_in_k_groups_stitch()
    print("Generated 5 Light + Dark SVG pairs in src/figures/ and src/figures/dark/")
