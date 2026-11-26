#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 18
(Design and Caches) using tools/figkit.py.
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


def dbl_arrow(x1, y, x2, tone="wire"):
    return (
        arrow(x1, y - 4, x2, y - 4, tone)
        + "\n"
        + arrow(x2, y + 4, x1, y + 4, tone)
    )


def gen_lru_cache_trace():
    H = 448
    b = []

    steps = [
        (
            "1. put(1,1), put(2,2)",
            "capacity = 2; newest at head",
            [("HEAD", "c-gray"), ("2:2", "c-blue"), ("1:1", "c-teal"), ("TAIL", "c-gray")],
            "map = {1 -> n1, 2 -> n2}",
        ),
        (
            "2. get(1) -> 1",
            "detach n1, moveToHead(n1)",
            [("HEAD", "c-gray"), ("1:1", "c-green"), ("2:2", "c-amber"), ("TAIL", "c-gray")],
            "n1 promoted; n2 becomes LRU",
        ),
        (
            "3. put(3,3) [full]",
            "addToHead(3), removeTail() = 2",
            [("HEAD", "c-gray"), ("3:3", "c-purple"), ("1:1", "c-green"), ("TAIL", "c-gray")],
            "evicted key 2; map = {1, 3}",
        ),
    ]

    for idx, (op, desc, nodes, map_txt) in enumerate(steps):
        ry = 86 + idx * 94
        b.append(f'  <text class="monob t-blue" x="28" y="{ry}">{escape(op)}</text>')
        b.append(f'  <text class="small muted" x="240" y="{ry}">{escape(desc)}</text>')

        x = 28
        nw, nh, gap = 82, 34, 32
        for j, (label, cls) in enumerate(nodes):
            b.append(f'  <rect class="{cls}" x="{x}" y="{ry + 12}" width="{nw}" height="{nh}" rx="7"/>')
            b.append(f'  <text class="monob" x="{x + nw/2:.0f}" y="{ry + 33}" text-anchor="middle">{escape(label)}</text>')
            if j < len(nodes) - 1:
                b.append(dbl_arrow(x + nw + 2, ry + 29, x + nw + gap - 2, "wire"))
            x += nw + gap

        b.append(f'  <rect class="c-gray" x="488" y="{ry + 12}" width="284" height="{nh}" rx="7"/>')
        b.append(f'  <text class="mono" x="500" y="{ry + 33}">{escape(map_txt)}</text>')

    # Invariant callout box
    b.append('  <rect class="c-blue" x="28" y="366" width="744" height="64" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="390">Coupling Invariant: HashMap keys == Active DLL nodes (head.next = MRU, tail.prev = LRU)</text>')
    b.append('  <text class="small" x="44" y="414">Sentinel HEAD and TAIL nodes eliminate all null checks during detach, addToHead, and removeTail.</text>')

    write_pair(
        "ch18_lru_cache_trace",
        H,
        "LRU Cache: Sentinel Doubly-Linked List Pointer Evolution",
        "State progression for LRUCache(2): put(1,1), put(2,2), get(1), put(3,3)",
        b,
    )


def gen_lfu_cache_trace():
    H = 456
    b = []

    # 3 stages stacked vertically
    stages = [
        (
            "Stage A: After put(1,1), put(2,2)   [minFreq = 1]",
            [("freq 1", "c-blue", "[ 1,  2 ]  (1 is LRU)"), ("freq 2", "c-gray", "[ empty ]")],
            "vals={1:1, 2:2}  |  freq={1:1, 2:1}",
        ),
        (
            "Stage B: After get(1) -> 1   [minFreq = 1, key 1 promoted]",
            [("freq 1", "c-amber", "[ 2 ]  (victim)"), ("freq 2", "c-green", "[ 1 ]")],
            "bucket 1 still non-empty -> minFreq stays 1",
        ),
        (
            "Stage C: After put(3,3) then get(3) -> 3   [evict 2, then minFreq -> 2]",
            [("freq 1", "c-gray", "[ empty ]  (3 promoted)"), ("freq 2", "c-purple", "[ 1,  3 ]  (1 is LRU)")],
            "evict 2 at put(3,3); get(3) empties bucket 1 -> minFreq = 2",
        ),
    ]

    for idx, (hdr, buckets, footer) in enumerate(stages):
        ry = 86 + idx * 102
        b.append(f'  <text class="monob t-blue" x="28" y="{ry}">{escape(hdr)}</text>')

        bx = 28
        for label, cls, content in buckets:
            b.append(f'  <rect class="{cls}" x="{bx}" y="{ry + 12}" width="356" height="40" rx="8"/>')
            b.append(f'  <text class="monob" x="{bx + 14}" y="{ry + 36}">{escape(label)}:</text>')
            b.append(f'  <text class="mono" x="{bx + 90}" y="{ry + 36}">{escape(content)}</text>')
            bx += 388

        b.append(f'  <text class="small muted" x="28" y="{ry + 70}">{escape(footer)}</text>')

    b.append('  <rect class="c-teal" x="28" y="384" width="744" height="54" rx="10"/>')
    b.append('  <text class="monob t-teal" x="44" y="406">O(1) minFreq Invariant: minFreq increases only by +1 when bucket[minFreq] empties on promotion,</text>')
    b.append('  <text class="small" x="44" y="426">and resets to 1 on any new insertion. LinkedHashSet preserves LRU tie-breaking inside each tier.</text>')

    write_pair(
        "ch18_lfu_cache_trace",
        H,
        "LFU Cache: Frequency-Bucket Promotion and minFreq Transitions",
        "Tracking key movement across ordered frequency tiers on LFUCache(2)",
        b,
    )


def gen_thread_safe_lru_trace():
    H = 420
    b = []

    # Top row: incoming concurrent requests
    reqs = [
        (28, "Thread T1", 'get("a")', "h & 3 = 0", "c-blue"),
        (220, "Thread T2", 'put("b", 2)', "h & 3 = 2", "c-green"),
        (412, "Thread T3", 'put("e", 5)', "h & 3 = 0", "c-amber"),
        (604, "Thread T4", 'get("d")', "h & 3 = 3", "c-purple"),
    ]
    for x, tname, op, route, cls in reqs:
        b.append(f'  <rect class="{cls}" x="{x}" y="84" width="168" height="62" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + 84}" y="106" text-anchor="middle">{escape(tname)}</text>')
        b.append(f'  <text class="mono" x="{x + 84}" y="124" text-anchor="middle">{escape(op)}</text>')
        b.append(f'  <text class="small muted" x="{x + 84}" y="140" text-anchor="middle">{escape(route)}</text>')

    # Middle router bar
    b.append('  <rect class="c-gray" x="28" y="176" width="744" height="34" rx="7"/>')
    b.append('  <text class="monob" x="400" y="198" text-anchor="middle">shardIndex = (h ^ (h &gt;&gt;&gt; 16)) &amp; (shardCount - 1)   [power-of-two bitmask]</text>')

    for x, _, _, _, _ in reqs:
        b.append(arrow(x + 84, 146, x + 84, 176, "wire"))

    # Bottom row: 4 shards
    shards = [
        (28, "Shard 0", "Lock 0: CONTENDED", "T1 then T3 serialize", "c-amber"),
        (220, "Shard 1", "Lock 1: IDLE", "capacity = cap / 4", "c-gray"),
        (412, "Shard 2", "Lock 2: PARALLEL", "T2 runs unblocked", "c-green"),
        (604, "Shard 3", "Lock 3: PARALLEL", "T4 runs unblocked", "c-purple"),
    ]
    for x, sname, lock_st, detail, cls in shards:
        b.append(f'  <rect class="{cls}" x="{x}" y="242" width="168" height="86" rx="8"/>')
        b.append(f'  <text class="monob" x="{x + 84}" y="266" text-anchor="middle">{escape(sname)}</text>')
        b.append(f'  <text class="small" x="{x + 84}" y="288" text-anchor="middle">{escape(lock_st)}</text>')
        b.append(f'  <text class="small muted" x="{x + 84}" y="310" text-anchor="middle">{escape(detail)}</text>')

    # Arrows from router to shards
    b.append(arrow(112, 210, 112, 242, "amber"))
    b.append(arrow(304, 210, 496, 242, "green"))
    b.append(arrow(496, 210, 132, 242, "amber", dash=True))
    b.append(arrow(688, 210, 688, 242, "purple"))

    b.append('  <rect class="c-blue" x="28" y="348" width="744" height="54" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="370">Throughput vs Global Exactness: Distinct shards execute in parallel with zero lock contention.</text>')
    b.append('  <text class="small" x="44" y="390">Each shard maintains exact local LRU order; eviction across shards approximates global LRU.</text>')

    write_pair(
        "ch18_thread_safe_lru_cache_trace",
        H,
        "Thread-Safe Sharded LRU Cache: Lock-Striped Request Routing",
        "Parallel execution across disjoint shards versus same-shard serialization (shardCount = 4)",
        b,
    )


def gen_insert_delete_getrandom_trace():
    H = 428
    b = []

    # Step 1: Initial state
    b.append('  <text class="monob t-blue" x="28" y="92">1. Before remove(20): dense array [10, 20, 30, 40] and index map</text>')
    vals1 = [("0", "10", "c-gray"), ("1", "20", "c-red"), ("2", "30", "c-gray"), ("3", "40", "c-green")]
    for i, (idx_s, val_s, cls) in enumerate(vals1):
        cx = 28 + i * 74
        b.append(f'  <rect class="{cls}" x="{cx}" y="106" width="64" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx + 32}" y="129" text-anchor="middle">{val_s}</text>')
        b.append(f'  <text class="small muted" x="{cx + 32}" y="156" text-anchor="middle">idx {idx_s}</text>')
    b.append('  <rect class="c-gray" x="348" y="106" width="424" height="36" rx="7"/>')
    b.append('  <text class="mono" x="362" y="129">map = { 10:0,  20:1 (target),  30:2,  40:3 (last) }</text>')

    # Step 2: Overwrite hole with last element
    b.append('  <text class="monob t-amber" x="28" y="196">2. Swap-overwrite: list[1] = last (40) and map[40] = 1</text>')
    vals2 = [("0", "10", "c-gray"), ("1", "40", "c-green"), ("2", "30", "c-gray"), ("3", "40", "c-amber")]
    for i, (idx_s, val_s, cls) in enumerate(vals2):
        cx = 28 + i * 74
        b.append(f'  <rect class="{cls}" x="{cx}" y="210" width="64" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx + 32}" y="233" text-anchor="middle">{val_s}</text>')
    b.append(arrow(250, 210, 134, 210, "green", dash=True))
    b.append('  <rect class="c-gray" x="348" y="210" width="424" height="36" rx="7"/>')
    b.append('  <text class="mono" x="362" y="233">map = { 10:0,  20:1,  30:2,  40:1 (updated) }</text>')

    # Step 3: Pop back and erase target
    b.append('  <text class="monob t-green" x="28" y="286">3. Pop back and erase map[20]: compact prefix [0..2] restored in O(1)</text>')
    vals3 = [("0", "10", "c-blue"), ("1", "40", "c-green"), ("2", "30", "c-blue")]
    for i, (idx_s, val_s, cls) in enumerate(vals3):
        cx = 28 + i * 74
        b.append(f'  <rect class="{cls}" x="{cx}" y="300" width="64" height="36" rx="7"/>')
        b.append(f'  <text class="monob" x="{cx + 32}" y="323" text-anchor="middle">{val_s}</text>')
    b.append('  <rect class="c-gray" x="348" y="300" width="424" height="36" rx="7"/>')
    b.append('  <text class="mono" x="362" y="323">map = { 10:0,  40:1,  30:2 }   |   P(each) = 1/3</text>')

    b.append('  <rect class="c-red" x="28" y="356" width="744" height="54" rx="10"/>')
    b.append('  <text class="monob t-red" x="44" y="378">Boundary Guard: When removing the final element (pos == size - 1),</text>')
    b.append('  <text class="small" x="44" y="398">Erase map[val] after updating map[last], or skip the overwrite when index == list.size.</text>')

    write_pair(
        "ch18_insert_delete_getrandom_trace",
        H,
        "RandomizedSet: Swap-Remove Bijection Preservation",
        "Eliminating interior gaps in O(1) to keep uniform random indexing exact",
        b,
    )


def gen_max_freq_stack_trace():
    H = 436
    b = []

    # Left panel: State after 6 pushes
    b.append('  <text class="monob t-blue" x="28" y="92">1. After push(5, 7, 5, 7, 4, 5)   [maxFreq = 3]</text>')
    tiers = [
        ("groups[3]", "c-purple", ["5"], "top = 5 (unique max)"),
        ("groups[2]", "c-blue", ["5", "7"], "top = 7 (more recent than 5)"),
        ("groups[1]", "c-teal", ["5", "7", "4"], "top = 4 (most recent freq-1)"),
    ]
    for i, (gname, cls, items, note) in enumerate(tiers):
        ry = 108 + i * 48
        b.append(f'  <text class="monob muted" x="28" y="{ry + 22}">{gname}</text>')
        for j, val in enumerate(items):
            cx = 132 + j * 54
            b.append(f'  <rect class="{cls}" x="{cx}" y="{ry}" width="46" height="32" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + 23}" y="{ry + 21}" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="320" y="{ry + 22}">{escape(note)}</text>')

    # Divider
    b.append('  <line class="hair" x1="28" y1="260" x2="772" y2="260"/>')

    # Bottom panel: 4 pops cascade
    b.append('  <text class="monob t-green" x="28" y="286">2. Four Consecutive pop() Calls: LIFO Tie-Breaking and maxFreq Cascade</text>')
    pops = [
        ("pop #1 -> 5", "from groups[3]", "empty -> maxFreq = 2", "c-purple"),
        ("pop #2 -> 7", "from groups[2]", "7 above 5; maxFreq = 2", "c-blue"),
        ("pop #3 -> 5", "from groups[2]", "empty -> maxFreq = 1", "c-blue"),
        ("pop #4 -> 4", "from groups[1]", "4 above 7,5; max = 1", "c-teal"),
    ]
    for i, (res, src, eff, cls) in enumerate(pops):
        cx = 28 + i * 190
        b.append(f'  <rect class="{cls}" x="{cx}" y="300" width="174" height="66" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx + 87}" y="322" text-anchor="middle">{escape(res)}</text>')
        b.append(f'  <text class="small" x="{cx + 87}" y="340" text-anchor="middle">{escape(src)}</text>')
        b.append(f'  <text class="small muted" x="{cx + 87}" y="356" text-anchor="middle">{escape(eff)}</text>')

    b.append('  <text class="small muted" x="28" y="402">Lower-tier copies remain intact, so popping frequency f exposes frequency f-1 in chronological order.</text>')

    write_pair(
        "ch18_maximum_frequency_stack_trace",
        H,
        "Maximum Frequency Stack: Stratified Frequency-Group Stacks",
        "Why retaining lower-tier copies guarantees O(1) push, pop, and recency tie-breaking",
        b,
    )


def gen_bst_iterator_trace():
    H = 440
    b = []

    steps = [
        (
            "1. init(root = 7)",
            "push left spine 7 -> 3",
            [("7", "c-blue"), ("3", "c-green")],
            "top = 3 (smallest); O(h) stack",
        ),
        (
            "2. next() -> 3",
            "pop 3; 3.right is null",
            [("7", "c-green")],
            "top = 7; no right spine pushed",
        ),
        (
            "3. next() -> 7",
            "pop 7; push 7.right spine 15 -> 9",
            [("15", "c-blue"), ("9", "c-purple")],
            "top = 9 (inorder successor of 7)",
        ),
        (
            "4. next() -> 9, then 15",
            "pop 9; pop 15; push 15.right (20)",
            [("20", "c-teal")],
            "top = 20; next() empties stack",
        ),
    ]

    for idx, (op, desc, stack_items, note) in enumerate(steps):
        ry = 86 + idx * 72
        b.append(f'  <text class="monob t-blue" x="28" y="{ry}">{escape(op)}</text>')
        b.append(f'  <text class="small muted" x="230" y="{ry}">{escape(desc)}</text>')

        b.append(f'  <rect class="c-gray" x="28" y="{ry + 10}" width="268" height="36" rx="7"/>')
        b.append(f'  <text class="small muted" x="40" y="{ry + 32}">stack:</text>')
        for j, (val, cls) in enumerate(stack_items):
            cx = 92 + j * 62
            b.append(f'  <rect class="{cls}" x="{cx}" y="{ry + 14}" width="52" height="28" rx="6"/>')
            b.append(f'  <text class="monob" x="{cx + 26}" y="{ry + 33}" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="286" y="{ry + 32}" text-anchor="end">top -&gt;</text>')

        b.append(f'  <rect class="c-gray" x="312" y="{ry + 10}" width="460" height="36" rx="7"/>')
        b.append(f'  <text class="mono" x="326" y="{ry + 32}">{escape(note)}</text>')

    b.append('  <rect class="c-blue" x="28" y="372" width="744" height="52" rx="10"/>')
    b.append('  <text class="monob t-blue" x="44" y="394">Amortized O(1) Invariant: Each BST node is pushed once and popped once (2n stack ops total).</text>')
    b.append('  <text class="small" x="44" y="414">Peak stack depth never exceeds tree height h because only one active left spine is held.</text>')

    write_pair(
        "ch18_bst_iterator_trace",
        H,
        "BST Iterator: Left-Spine Stack Evolution",
        "Suspending iterative inorder traversal on [7, 3, 15, null, null, 9, 20] in O(h) space",
        b,
    )


def main():
    gen_lru_cache_trace()
    gen_lfu_cache_trace()
    gen_thread_safe_lru_trace()
    gen_insert_delete_getrandom_trace()
    gen_max_freq_stack_trace()
    gen_bst_iterator_trace()
    print("Generated 6 Chapter 18 secondary Light+Dark SVG pairs.")


if __name__ == "__main__":
    main()
