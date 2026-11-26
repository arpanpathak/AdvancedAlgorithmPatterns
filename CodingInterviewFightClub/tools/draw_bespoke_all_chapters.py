#!/usr/bin/env python3
"""Bespoke textbook-grade Light + Dark SVG diagrams for flagship problems
across all 18 chapters of *Advanced Algorithmic Patterns*.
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


def gen_knapsack():
    H = 410
    b = []
    # weights=[1,3,4], values=[15,20,30], W=4
    mat = [
        [0, 0, 0, 0, 0],
        [0, 15, 15, 15, 15],
        [0, 15, 15, 20, 35],
        [0, 15, 15, 20, 35],
    ]
    rows = ["0 items", "w=1, v=15", "w=3, v=20", "w=4, v=30"]
    b.append('  <text class="monob t-blue" x="28" y="90">2D DP Table: dp[i][w] = max(skip: dp[i-1][w], take: v[i] + dp[i-1][w - wt[i]])</text>')
    ox, oy, cw, ch = 156, 126, 84, 46
    for c in range(5):
        b.append(f'  <text class="monob t-purple" x="{ox + c*cw + 38}" y="114" text-anchor="middle">cap={c}</text>')
    for r in range(4):
        b.append(f'  <text class="mono muted" x="142" y="{oy + r*ch + 28}" text-anchor="end">{rows[r]}</text>')
        for c in range(5):
            x, y = ox + c * cw, oy + r * ch
            hi = (r, c) in {(2, 4), (3, 4), (1, 1), (0, 0)}
            cls = "m-teal" if (r, c) == (3, 4) else ("c-teal" if hi else "c-gray")
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="76" height="38" rx="6"/>')
            b.append(f'  <text class="monob" x="{x+38}" y="{y+24}" text-anchor="middle">{mat[r][c]}</text>')
    b.append('  <rect class="c-purple" x="28" y="324" width="744" height="66" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="348">Rolling-Array Rule: iterate w from W down to wt[i] so dp[w - wt[i]] still holds row (i - 1)</text>')
    b.append('  <text class="mono muted" x="46" y="370">Optimal selection: item 1 (w=1, v=15) + item 2 (w=3, v=20) = 35  |  Time: O(nW), Space: O(W)</text>')
    write_pair("ch02_zero_one_knapsack", H, "0/1 Knapsack: Choice Matrix and Reverse-Capacity Rolling Array",
               "Items [(w=1,v=15), (w=3,v=20), (w=4,v=30)], Capacity W = 4  |  Optimal value = 35", b)


def gen_merge_intervals():
    H = 360
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Sort by Start Coordinate, Then Sweep and Extend Right Endpoint on Overlap</text>')
    raw = [(60, 120, 114, "[1, 3]", "c-blue"), (105, 195, 152, "[2, 6]", "c-blue"), (280, 160, 190, "[8, 10]", "c-purple"), (520, 180, 228, "[15, 18]", "c-amber")]
    for x, w, y, lbl, cls in raw:
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="28" rx="6"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="{y+19}" text-anchor="middle">{lbl}</text>')
    b.append('  <line class="hair" x1="28" y1="272" x2="772" y2="272"/>')
    b.append('  <text class="monob t-teal" x="28" y="294">Merged Output:</text>')
    merged = [(60, 240, "[1, 6] (merged)"), (280, 160, "[8, 10]"), (520, 180, "[15, 18]")]
    for x, w, lbl in merged:
        b.append(f'  <rect class="m-teal" x="{x}" y="306" width="{w}" height="32" rx="7"/>')
        b.append(f'  <text class="monob" x="{x + w/2:.0f}" y="327" text-anchor="middle">{lbl}</text>')
    write_pair("ch03_merge_intervals", H, "Merge Intervals: Sorted Sweep-Line Union",
               "Input [[1,3],[2,6],[8,10],[15,18]]  |  Overlap iff next.start <= curr.end  |  O(n log n)", b)


def gen_reverse_ll():
    H = 370
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">In-Place Three-Pointer Rewiring (prev, curr, next_saved) and Arena Equivalent</text>')
    vals = ["1", "2", "3", "4"]
    b.append('  <text class="mono muted" x="28" y="122">Before:</text>')
    for i, v in enumerate(vals):
        x = 120 + i * 150
        b.append(f'  <rect class="c-blue" x="{x}" y="104" width="96" height="34" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+48}" y="126" text-anchor="middle">[{i}] v={v}</text>')
        if i < 3:
            b.append(f'  <line class="w-blue" x1="{x+96}" y1="121" x2="{x+150}" y2="121" stroke-width="2"/>')
    b.append('  <text class="mono muted" x="28" y="198">Mid-Step:</text>')
    for i, v in enumerate(vals):
        x = 120 + i * 150
        cls = "c-teal" if i < 2 else "c-amber"
        b.append(f'  <rect class="{cls}" x="{x}" y="180" width="96" height="34" rx="7"/>')
        b.append(f'  <text class="monob" x="{x+48}" y="202" text-anchor="middle">[{i}] v={v}</text>')
    b.append('  <line class="w-teal" x1="270" y1="197" x2="216" y2="197" stroke-width="2.4"/>')
    b.append('  <line class="w-amber" x1="516" y1="197" x2="570" y2="197" stroke-width="2"/>')
    b.append('  <text class="monob t-teal" x="318" y="172" text-anchor="middle">prev</text>')
    b.append('  <text class="monob t-amber" x="468" y="172" text-anchor="middle">curr</text>')
    b.append('  <text class="monob t-purple" x="618" y="172" text-anchor="middle">next</text>')
    b.append('  <rect class="c-teal" x="28" y="246" width="744" height="100" rx="9"/>')
    b.append('  <text class="monob t-teal" x="46" y="272">Loop Invariant: [0..prev] is fully reversed; [curr..n-1] retains original forward links.</text>')
    b.append('  <text class="mono" x="46" y="296">Arena Rust: let next = nodes[c].next; nodes[c].next = prev; prev = Some(c); curr = next;</text>')
    b.append('  <text class="mono muted" x="46" y="320">Zero heap allocations, zero Rc&lt;RefCell&gt; borrow checks  |  Time: O(n), Space: O(1)</text>')
    write_pair("ch04_reverse_linked_list", H, "Reverse Linked List: In-Place Pointer & Arena Index Reversal",
               "Save next -> flip curr.next = prev -> advance (prev, curr)  |  O(n) time, O(1) space", b)


def gen_diameter_tree():
    H = 390
    b = []
    pts = [(240, 114, "1", "h=2, d=3"), (140, 192, "2", "h=1, d=2"), (340, 192, "3", "h=0, d=0"), (84, 274, "4", "h=0"), (196, 274, "5", "h=0")]
    edges = [(0, 1, True), (0, 2, True), (1, 3, True), (1, 4, False)]
    b.append('  <text class="monob t-blue" x="28" y="90">Post-Order Height Return vs. Global Through-Node Diameter Candidate</text>')
    for u, v, hi in edges:
        b.append(f'  <line class="{"w-teal" if hi else "w-wire"}" x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke-width="{"2.8" if hi else "1.8"}"/>')
    for i, (x, y, lbl, ann) in enumerate(pts):
        cls = "m-teal" if i in (0, 1, 2, 3) else "c-blue"
        b.append(f'  <circle class="{cls}" cx="{x}" cy="{y}" r="22"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y+5}" text-anchor="middle">{lbl}</text>')
        b.append(f'  <text class="small muted" x="{x}" y="{y+36}" text-anchor="middle">{ann}</text>')
    b.append('  <rect class="c-purple" x="430" y="110" width="342" height="196" rx="10"/>')
    b.append('  <text class="monob t-purple" x="448" y="138">Post-Order Contract at Node u</text>')
    b.append('  <text class="mono" x="448" y="168">1. Base case: height(None) = -1</text>')
    b.append('  <text class="mono" x="448" y="194">2. L = height(u.left), R = height(u.right)</text>')
    b.append('  <text class="monob t-teal" x="448" y="220">3. best = max(best, L + R + 2)</text>')
    b.append('  <text class="mono" x="448" y="246">4. Return 1 + max(L, R) to parent</text>')
    b.append('  <text class="mono muted" x="448" y="280">Optimal path: 4 -&gt; 2 -&gt; 1 -&gt; 3 (3 edges)</text>')
    b.append('  <text class="mono muted" x="28" y="366">Time: O(n) single post-order traversal  |  Space: O(h) recursion stack  |  Arena &amp; LeetCode Rust tabs</text>')
    write_pair("ch05_diameter_of_binary_tree", H, "Diameter of Binary Tree: Post-Order Height & Global Optimum",
               "Each node returns single-branch height while testing the two-branch span L + R + 2", b)


def gen_course_schedule():
    H = 380
    b = []
    pts = [(110, 180, "0", "in=0"), (290, 124, "1", "in=1"), (290, 236, "2", "in=1"), (490, 180, "3", "in=2"), (680, 180, "4", "in=1")]
    edges = [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]
    b.append('  <text class="monob t-blue" x="28" y="90">Kahn Topological Sort: Repeatedly Pop Zero-Indegree Vertices and Decrement Neighbors</text>')
    for u, v in edges:
        b.append(f'  <line class="w-teal" x1="{pts[u][0]+34}" y1="{pts[u][1]}" x2="{pts[v][0]-34}" y2="{pts[v][1]}" stroke-width="2.2"/>')
    for i, (x, y, lbl, ind) in enumerate(pts):
        cls = "m-teal" if i == 0 else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x-34}" y="{y-22}" width="68" height="44" rx="10"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y}" text-anchor="middle">C{lbl}</text>')
        b.append(f'  <text class="small muted" x="{x}" y="{y+16}" text-anchor="middle">{ind}</text>')
    b.append('  <rect class="c-purple" x="28" y="294" width="744" height="66" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="318">BFS Queue Evolution: [0] -&gt; pop 0, push 1,2 -&gt; pop 1,2, push 3 -&gt; pop 3, push 4 -&gt; processed = 5 == N</text>')
    b.append('  <text class="mono muted" x="46" y="340">Cycle Detection Invariant: graph is a DAG iff processed count == N  |  Time: O(V + E), Space: O(V + E)</text>')
    write_pair("ch06_course_schedule", H, "Course Schedule: Kahn Indegree Queue & Cycle Invariant",
               "Directed prerequisite DAG: zero-indegree frontier peels off vertices in valid topological order", b)


def gen_n_queens():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">4-Queens Constraint Board: O(1) Attack Checks via col, diag (r-c), and anti-diag (r+c) Sets</text>')
    queens = {(0, 1), (1, 3), (2, 0), (3, 2)}
    ox, oy, s = 56, 114, 54
    for r in range(4):
        for c in range(4):
            x, y = ox + c * s, oy + r * s
            has_q = (r, c) in queens
            cls = "m-teal" if has_q else ("c-blue" if (r + c) % 2 == 0 else "c-gray")
            b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="48" height="48" rx="6"/>')
            if has_q:
                b.append(f'  <text class="monob" x="{x+24}" y="{y+30}" text-anchor="middle">Q</text>')
    b.append('  <rect class="c-purple" x="320" y="114" width="452" height="214" rx="10"/>')
    b.append('  <text class="monob t-purple" x="338" y="142">Row-by-Row Backtracking &amp; Pruning</text>')
    b.append('  <text class="mono" x="338" y="172">Row 0: place Q at (0, 1)  | cols={1}, d={-1}, ad={1}</text>')
    b.append('  <text class="mono" x="338" y="198">Row 1: cols 0,1,2 attacked -&gt; place Q at (1, 3)</text>')
    b.append('  <text class="mono" x="338" y="224">Row 2: place Q at (2, 0)  | cols={0,1,3}</text>')
    b.append('  <text class="monob t-teal" x="338" y="250">Row 3: place Q at (3, 2)  -&gt; valid solution!</text>')
    b.append('  <text class="mono muted" x="338" y="286">Undo sets on return (choose -&gt; explore -&gt; unchoose).</text>')
    b.append('  <text class="mono muted" x="338" y="308">Time: O(N!) upper bound with aggressive pruning.</text>')
    write_pair("ch12_n_queens", H, "N-Queens: Diagonal Indexing and Backtracking Pruning",
               "4x4 valid configuration [(0,1), (1,3), (2,0), (3,2)] verified in O(1) per placement", b)


def gen_trie():
    H = 380
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">Shared-Prefix Trie Automaton ("app", "apple", "bat") &amp; Contiguous Arena Layout</text>')
    pts = [(220, 118, "root"), (130, 184, "a"), (310, 184, "b"), (130, 246, "p"), (310, 246, "a"), (130, 308, "p*"), (310, 308, "t*")]
    for u, v in [(0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 6)]:
        b.append(f'  <line class="w-teal" x1="{pts[u][0]}" y1="{pts[u][1]}" x2="{pts[v][0]}" y2="{pts[v][1]}" stroke-width="2"/>')
    for x, y, lbl in pts:
        term = lbl.endswith("*")
        cls = "m-teal" if term else "c-blue"
        b.append(f'  <circle class="{cls}" cx="{x}" cy="{y}" r="20"/>')
        b.append(f'  <text class="monob" x="{x}" y="{y+5}" text-anchor="middle">{lbl}</text>')
    b.append('  <rect class="c-teal" x="412" y="108" width="360" height="224" rx="10"/>')
    b.append('  <text class="monob t-teal" x="430" y="136">Idiomatic Arena Trie (Zero Box/Rc)</text>')
    b.append('  <text class="mono" x="430" y="166">struct TrieNode {</text>')
    b.append('  <text class="mono" x="446" y="188">children: [Option&lt;usize&gt;; 26],</text>')
    b.append('  <text class="mono" x="446" y="210">is_end: bool,</text>')
    b.append('  <text class="mono" x="430" y="232">}</text>')
    b.append('  <text class="mono" x="430" y="262">nodes: Vec&lt;TrieNode&gt; // root = 0</text>')
    b.append('  <text class="mono muted" x="430" y="294">Insert / Search / StartsWith: O(L)</text>')
    b.append('  <text class="mono muted" x="430" y="314">Contiguous Vec avoids 26-way heap chasing.</text>')
    write_pair("ch13_implement_trie", H, "Implement Trie (Prefix Tree): Automaton & Arena Vec<TrieNode>",
               "Shared prefixes collapse redundant comparisons; * denotes terminal word nodes", b)


def gen_lru_cache():
    H = 400
    b = []
    b.append('  <text class="monob t-blue" x="28" y="90">O(1) LRU Cache: HashMap&lt;Key, NodeIndex&gt; + Intrusive Doubly-Linked Arena Vec&lt;Node&gt;</text>')
    b.append('  <rect class="c-blue" x="28" y="108" width="236" height="162" rx="10"/>')
    b.append('  <text class="monob t-blue" x="146" y="134" text-anchor="middle">HashMap&lt;K, NodeIndex&gt;</text>')
    for i, row in enumerate(["key=1 -&gt; slot 0", "key=3 -&gt; slot 1", "key=2 -&gt; (evicted)"]):
        y = 148 + i * 36
        b.append(f'  <rect class="card" x="44" y="{y}" width="204" height="28" rx="6"/>')
        b.append(f'  <text class="mono" x="146" y="{y+19}" text-anchor="middle">{row}</text>')
    b.append('  <line class="w-purple" x1="264" y1="188" x2="314" y2="188" stroke-width="2.4"/>')
    b.append('  <rect class="c-teal" x="314" y="108" width="458" height="162" rx="10"/>')
    b.append('  <text class="monob t-teal" x="543" y="134" text-anchor="middle">Arena Vec&lt;Node&gt; (head = Some(1), tail = Some(0))</text>')
    for i, row in enumerate(["[0] k=1, v=1 | prev: Some(1) | next: None (LRU)", "[1] k=3, v=3 | prev: None    | next: Some(0) (MRU)", "put(3,3) reuses evicted slot 1 in place (zero alloc)"]):
        y = 148 + i * 36
        b.append(f'  <rect class="card" x="330" y="{y}" width="426" height="28" rx="6"/>')
        b.append(f'  <text class="mono" x="543" y="{y+19}" text-anchor="middle">{row}</text>')
    b.append('  <rect class="c-purple" x="28" y="290" width="744" height="88" rx="9"/>')
    b.append('  <text class="monob t-purple" x="46" y="314">State Trace (cap = 2): put(1,1) -&gt; put(2,2) -&gt; get(1) promotes 1 -&gt; put(3,3) evicts tail (2) &amp; reuses slot</text>')
    b.append('  <text class="mono" x="46" y="338">Helpers: detach(i) unlinks prev/next; push_front(i) sets head; evict() detaches tail &amp; returns slot.</text>')
    b.append('  <text class="mono muted" x="46" y="362">Time: O(1) get &amp; put  |  Space: O(capacity) contiguous Vec&lt;Node&gt;  |  Matches LruCacheArena.rs</text>')
    write_pair("ch18_lru_cache", H, "LRU Cache: O(1) HashMap Index + Contiguous Arena Doubly-Linked List",
               "Zero Rc<RefCell> overhead: evicted arena slots are recycled in-place in O(1)", b)


def main():
    gen_knapsack()
    gen_merge_intervals()
    gen_reverse_ll()
    gen_diameter_tree()
    gen_course_schedule()
    gen_n_queens()
    gen_trie()
    gen_lru_cache()
    print("Generated 8 more bespoke textbook-grade Light + Dark SVGs across Ch 02, 03, 04, 05, 06, 12, 13, 18.")


if __name__ == "__main__":
    main()
