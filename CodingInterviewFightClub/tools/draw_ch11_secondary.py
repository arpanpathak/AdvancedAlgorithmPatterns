#!/usr/bin/env python3
"""Secondary Light + Dark Material Design SVG diagrams for Chapter 11
(Greedy) using tools/figkit.py.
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


def gen_jump_game_ii_trace():
    H = 396
    b = []
    nums = [2, 3, 1, 1, 4]
    x0, cw = 110, 126

    # Layer brackets above array
    b.append('  <rect class="c-blue" x="110" y="82" width="114" height="24" rx="6"/>')
    b.append('  <text class="monob t-blue" x="167" y="99" text-anchor="middle">Layer 0 (0 jumps)</text>')
    b.append('  <rect class="c-teal" x="236" y="82" width="240" height="24" rx="6"/>')
    b.append('  <text class="monob t-teal" x="356" y="99" text-anchor="middle">Layer 1 (1 jump): [1..2]</text>')
    b.append('  <rect class="c-green" x="488" y="82" width="240" height="24" rx="6"/>')
    b.append('  <text class="monob t-green" x="608" y="99" text-anchor="middle">Layer 2 (2 jumps): [3..4]</text>')

    # Array cells
    b.append('  <text class="small muted" x="28" y="140">Index i</text>')
    b.append('  <text class="small muted" x="28" y="172">nums[i]</text>')
    tones = ["c-blue", "c-teal", "c-teal", "c-green", "c-green"]
    for i, val in enumerate(nums):
        cx = x0 + i * cw
        b.append(f'  <text class="small muted" x="{cx + 57}" y="132" text-anchor="middle">i = {i}</text>')
        b.append(f'  <rect class="{tones[i]}" x="{cx}" y="142" width="114" height="44" rx="8"/>')
        b.append(f'  <text class="monob" x="{cx + 57}" y="164" text-anchor="middle">{val}</text>')
        b.append(f'  <text class="small muted" x="{cx + 57}" y="180" text-anchor="middle">reach = {i + val}</text>')

    # Vertical fence markers at currentEnd = 0, 2, 4
    for fence_i, label in [(0, "end = 0"), (2, "end = 2"), (4, "end = 4")]:
        fx = x0 + fence_i * cw + 118
        if fence_i == 4:
            fx = x0 + fence_i * cw + 114
        b.append(f'  <line x1="{fx}" y1="112" x2="{fx}" y2="322" class="w-amber" stroke-width="1.6" stroke-dasharray="4 4"/>')

    # Step rows showing farthest and fence updates
    rows = [
        ("i = 0", 0, 2, "blue"),
        ("i = 1", 1, 4, "teal"),
        ("i = 2", 2, 3, "amber"),
        ("i = 3", 3, 4, "green"),
    ]
    for idx, (lbl, s_i, e_i, tone) in enumerate(rows):
        ry = 204 + idx * 30
        b.append(f'  <text class="monob muted" x="28" y="{ry + 15}">{lbl}</text>')
        sx = x0 + s_i * cw + 16
        ex = x0 + min(e_i, 4) * cw + 98
        b.append(f'  <rect class="c-{tone}" x="{sx}" y="{ry}" width="{ex - sx}" height="22" rx="6"/>')
        b.append(f'  <text class="small" x="{(sx + ex)/2:.0f}" y="{ry + 15}" text-anchor="middle">[{s_i} .. {e_i}]</text>')

    # Replace cramped inline notes with a clean state summary panel below bars? No, place clean trace table lines?
    # Better: clear step boxes on right or below. Let's place a clean 2-row trace card below bars!
    b.append('  <rect class="c-gray" x="28" y="332" width="744" height="48" rx="8"/>')
    b.append('  <text class="mono" x="44" y="353">Fence transitions: i=0 (end 0 -&gt; 2, jumps=1), i=1 (farthest=4), i=2 (end 2 -&gt; 4, jumps=2).</text>')
    b.append('  <text class="small muted" x="44" y="371">Invariant: every index in Layer k+1 requires at least one jump from Layer k; farthest maximizes each boundary.</text>')

    write_pair(
        "ch11_jump_game_ii_trace",
        H,
        "Jump Game II: Layer-Fence Frontier Progression",
        "Tracing nums = [2, 3, 1, 1, 4] as implicit BFS levels without materializing edges",
        b,
    )


def gen_meeting_rooms_ii_trace():
    H = 416
    b = []
    # Timeline panel (left)
    b.append('  <text class="monob t-blue" x="28" y="92">1. Sorted Meeting Timeline (by Start Time)</text>')
    tx0, tw = 96, 360  # t in [0, 30] -> 12 px per unit
    scale = tw / 30.0

    # Axis ticks
    b.append(f'  <line class="hair" x1="{tx0}" y1="114" x2="{tx0 + tw}" y2="114"/>')
    for t in (0, 5, 10, 15, 20, 25, 30):
        px = tx0 + t * scale
        b.append(f'  <line class="hair" x1="{px:.1f}" y1="110" x2="{px:.1f}" y2="258"/>')
        b.append(f'  <text class="small muted" x="{px:.1f}" y="106" text-anchor="middle">{t}</text>')

    # Room 1 lane
    b.append('  <text class="small muted" x="28" y="156">Room 1</text>')
    b.append(f'  <rect class="c-blue" x="{tx0}" y="134" width="{30 * scale:.1f}" height="34" rx="8"/>')
    b.append(f'  <text class="monob t-blue" x="{tx0 + 15 * scale:.1f}" y="156" text-anchor="middle">[0, 30]</text>')

    # Room 2 lane
    b.append('  <text class="small muted" x="28" y="216">Room 2</text>')
    b.append(f'  <rect class="c-amber" x="{tx0 + 5 * scale:.1f}" y="194" width="{5 * scale:.1f}" height="34" rx="8"/>')
    b.append(f'  <text class="monob t-amber" x="{tx0 + 7.5 * scale:.1f}" y="216" text-anchor="middle">[5,10]</text>')

    b.append(f'  <rect class="c-green" x="{tx0 + 15 * scale:.1f}" y="194" width="{5 * scale:.1f}" height="34" rx="8"/>')
    b.append(f'  <text class="monob t-green" x="{tx0 + 17.5 * scale:.1f}" y="216" text-anchor="middle">[15,20]</text>')

    # Reuse arrow between [5,10] and [15,20]
    b.append(arrow(tx0 + 10 * scale + 2, 211, tx0 + 15 * scale - 2, 211, tone="green", dash=True))
    b.append(f'  <text class="small t-green" x="{tx0 + 12.5 * scale:.1f}" y="246" text-anchor="middle">reuse (15 &gt;= 10)</text>')

    # Right panel: Min-heap evolution
    rx = 486
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Min-Heap of Active End Times</text>')
    steps = [
        ("Start [0, 30]", "Empty heap -> allocate Room 1", "Heap: [30]", "blue"),
        ("Start [5, 10]", "5 &lt; peek(30) -> allocate Room 2", "Heap: [10, 30]", "amber"),
        ("Start [15, 20]", "15 &gt;= peek(10) -> pop 10, push 20", "Heap: [20, 30]", "green"),
    ]
    for idx, (head, desc, heap_s, tone) in enumerate(steps):
        sy = 108 + idx * 72
        b.append(f'  <rect class="c-{tone}" x="{rx}" y="{sy}" width="286" height="60" rx="8"/>')
        b.append(f'  <text class="monob t-{tone}" x="{rx + 12}" y="{sy + 21}">{escape(head)}</text>')
        b.append(f'  <text class="small" x="{rx + 12}" y="{sy + 40}">{desc}</text>')
        b.append(f'  <text class="monob" x="{rx + 274}" y="{sy + 21}" text-anchor="end">{escape(heap_s)}</text>')

    # Bottom invariant box
    b.append('  <rect class="c-gray" x="28" y="344" width="744" height="54" rx="8"/>')
    b.append('  <text class="monob" x="44" y="366">Heap-Top Sufficiency Invariant</text>')
    b.append('  <text class="small muted" x="44" y="386">Only the earliest-ending active room (min-heap root) needs comparison; if it is still busy, every other room is also busy.</text>')

    write_pair(
        "ch11_meeting_rooms_ii_trace",
        H,
        "Meeting Rooms II: Min-Heap Room Reuse Trace",
        "Chronological sweep on [[0,30], [5,10], [15,20]] contrasting allocation against reuse",
        b,
    )


def gen_refueling_stops_trace():
    H = 420
    b = []
    # Highway axis
    b.append('  <text class="monob t-blue" x="28" y="92">1. Highway Stations and Reach Frontier (target = 100, startFuel = 10)</text>')
    hx0, hw = 56, 688  # pos in [0, 110]
    sc = hw / 110.0
    b.append(f'  <line class="hair" x1="{hx0}" y1="142" x2="{hx0 + hw}" y2="142"/>')

    markers = [
        (0, "Start", "0", "gray"),
        (10, "+60", "10", "amber"),
        (20, "+30", "20", "blue"),
        (30, "+30", "30", "blue"),
        (60, "+40", "60", "green"),
        (100, "Target", "100", "purple"),
    ]
    for pos, top_lbl, bot_lbl, tone in markers:
        px = hx0 + pos * sc
        b.append(f'  <circle cx="{px:.1f}" cy="142" r="6" class="a-{tone}"/>')
        b.append(f'  <text class="monob t-{tone}" x="{px:.1f}" y="126" text-anchor="middle">{top_lbl}</text>')
        b.append(f'  <text class="small muted" x="{px:.1f}" y="162" text-anchor="middle">{bot_lbl}</text>')

    # Reach bars
    b.append('  <text class="small muted" x="28" y="190">Reach</text>')
    bars = [
        (0, 10, 176, "gray", "Init: 10"),
        (0, 70, 206, "amber", "After Stop 1 (pop 60): reach = 70"),
        (0, 110, 236, "green", "After Stop 2 (pop 40): reach = 110 >= 100"),
    ]
    for s, e, y, tone, lbl in bars:
        x1 = hx0 + s * sc
        x2 = hx0 + e * sc
        b.append(f'  <rect class="c-{tone}" x="{x1:.1f}" y="{y}" width="{x2 - x1:.1f}" height="22" rx="6"/>')
        tx = x2 + 10 if e < 40 else (x1 + x2) / 2
        anc = "start" if e < 40 else "middle"
        b.append(f'  <text class="small" x="{tx:.1f}" y="{y + 15}" text-anchor="{anc}">{escape(lbl)}</text>')

    # Max-heap state cards
    b.append('  <text class="monob t-purple" x="28" y="286">2. Retroactive Max-Heap State Transitions</text>')
    cards = [
        ("Stage 0 (reach = 10)", "Bypass (10, 60)", "Heap: [60]", "Pop 60 -> reach = 70", "amber"),
        ("Stage 1 (reach = 70)", "Bypass (20,30), (30,30), (60,40)", "Heap: [40, 30, 30]", "Pop 40 -> reach = 110", "green"),
        ("Stage 2 (reach = 110)", "reach >= target (100)", "Heap: [30, 30]", "Done: 2 stops total", "blue"),
    ]
    for idx, (t1, t2, t3, t4, tone) in enumerate(cards):
        cx = 28 + idx * 252
        b.append(f'  <rect class="c-{tone}" x="{cx}" y="298" width="240" height="98" rx="8"/>')
        b.append(f'  <text class="monob t-{tone}" x="{cx + 12}" y="320">{escape(t1)}</text>')
        b.append(f'  <text class="small" x="{cx + 12}" y="342">{escape(t2)}</text>')
        b.append(f'  <text class="monob" x="{cx + 12}" y="364">{escape(t3)}</text>')
        b.append(f'  <text class="small muted" x="{cx + 12}" y="384">{escape(t4)}</text>')

    write_pair(
        "ch11_minimum_number_of_refueling_stops_trace",
        H,
        "Minimum Refueling Stops: Deferred Max-Heap Frontier",
        "Bypassing stations into a max-heap and refueling retroactively only when reach stalls",
        b,
    )


def gen_non_overlapping_intervals_trace():
    H = 396
    b = []
    b.append('  <text class="monob t-blue" x="28" y="92">1. Intervals Sorted by Finish Time: [1,2], [2,3], [1,3], [3,4]</text>')
    x0, sc = 120, 120  # x in [0, 5]

    for t in range(1, 5):
        px = x0 + (t - 1) * sc
        b.append(f'  <line class="hair" x1="{px}" y1="112" x2="{px}" y2="274"/>')
        b.append(f'  <text class="small muted" x="{px}" y="106" text-anchor="middle">{t}</text>')

    rows = [
        (1, 2, "green", "KEEP [1, 2]", "prevEnd = 2"),
        (2, 3, "green", "KEEP [2, 3]", "2 >= 2 -> prevEnd = 3"),
        (1, 3, "red", "DROP [1, 3]", "1 < 3 (overlap) -> removals = 1"),
        (3, 4, "green", "KEEP [3, 4]", "3 >= 3 -> prevEnd = 4"),
    ]
    for idx, (s, e, tone, lbl, note) in enumerate(rows):
        ry = 122 + idx * 38
        bx = x0 + (s - 1) * sc
        bw = (e - s) * sc
        b.append(f'  <text class="small muted" x="28" y="{ry + 20}">Step {idx + 1}</text>')
        b.append(f'  <rect class="c-{tone}" x="{bx}" y="{ry}" width="{bw}" height="28" rx="6"/>')
        b.append(f'  <text class="monob t-{tone}" x="{bx + bw/2:.0f}" y="{ry + 19}" text-anchor="middle">{escape(lbl)}</text>')
        b.append(f'  <text class="small muted" x="510" y="{ry + 19}">{escape(note)}</text>')

    # Exchange dominance summary box
    b.append('  <rect class="c-gray" x="28" y="294" width="744" height="84" rx="8"/>')
    b.append('  <text class="monob t-purple" x="44" y="318">Exchange Argument: Earliest Finish Time Dominates Remaining Horizon</text>')
    b.append('  <text class="small" x="44" y="340">Keeping [1, 2] leaves [2, +inf) available, whereas keeping [1, 3] leaves only [3, +inf).</text>')
    b.append('  <text class="small muted" x="44" y="362">Any valid schedule after [1, 3] remains valid after [1, 2], so choosing the smallest end time never reduces capacity.</text>')

    write_pair(
        "ch11_non_overlapping_intervals_trace",
        H,
        "Non-Overlapping Intervals: Earliest-Finish Sweep & Exchange Dominance",
        "Sorting by end time guarantees each retained interval maximizes remaining timeline space",
        b,
    )


def gen_task_scheduler_trace():
    H = 404
    b = []
    # Left: Frame geometry for tasks=[A,A,A,B,B,B], n=2
    b.append('  <text class="monob t-blue" x="28" y="92">1. Cooling-Frame Geometry (tasks = [A,A,A,B,B,B], n = 2)</text>')
    gx0, gy0 = 110, 114
    cw, ch = 84, 42
    grid = [
        [("A", "blue"), ("B", "teal"), ("idle", "amber")],
        [("A", "blue"), ("B", "teal"), ("idle", "amber")],
        [("A", "blue"), ("B", "teal"), None],
    ]
    for r, row in enumerate(grid):
        ry = gy0 + r * (ch + 12)
        rlbl = f"Frame {r + 1}" if r < 2 else "Tail row"
        b.append(f'  <text class="small muted" x="28" y="{ry + 26}">{rlbl}</text>')
        for c, cell in enumerate(row):
            cx = gx0 + c * (cw + 12)
            if cell is None:
                b.append(f'  <rect class="hair" x="{cx}" y="{ry}" width="{cw}" height="{ch}" rx="8" stroke-dasharray="4 4"/>')
                b.append(f'  <text class="small muted" x="{cx + cw/2:.0f}" y="{ry + 26}" text-anchor="middle">(unused)</text>')
            else:
                txt, tone = cell
                b.append(f'  <rect class="c-{tone}" x="{cx}" y="{ry}" width="{cw}" height="{ch}" rx="8"/>')
                b.append(f'  <text class="monob t-{tone}" x="{cx + cw/2:.0f}" y="{ry + 26}" text-anchor="middle">{txt}</text>')

    # Dimension labels below grid
    b.append('  <text class="small muted" x="248" y="286" text-anchor="middle">Width = n + 1 = 3 slots per full frame</text>')
    b.append('  <text class="small muted" x="248" y="306" text-anchor="middle">(maxFreq - 1) * (n + 1) + maxCount = 2 * 3 + 2 = 8</text>')

    # Right: Two regimes comparison
    rx = 436
    b.append(f'  <text class="monob t-purple" x="{rx}" y="92">2. Two Regimes of the Lower Bound</text>')
    b.append(f'  <rect class="c-amber" x="{rx}" y="114" width="336" height="90" rx="8"/>')
    b.append(f'  <text class="monob t-amber" x="{rx + 14}" y="138">Regime A: Cooldown-Bound (Idle Slots)</text>')
    b.append(f'  <text class="small" x="{rx + 14}" y="160">Few distinct tasks relative to cooldown n.</text>')
    b.append(f'  <text class="mono" x="{rx + 14}" y="182">time = (maxFreq - 1)*(n + 1) + maxCount</text>')

    b.append(f'  <rect class="c-green" x="{rx}" y="218" width="336" height="90" rx="8"/>')
    b.append(f'  <text class="monob t-green" x="{rx + 14}" y="242">Regime B: Task-Bound (Zero Idle Slots)</text>')
    b.append(f'  <text class="small" x="{rx + 14}" y="264">Remaining tasks fill and expand all frames.</text>')
    b.append(f'  <text class="mono" x="{rx + 14}" y="286">time = tasks.len()  (never shorter)</text>')

    # Bottom invariant strip
    b.append('  <rect class="c-gray" x="28" y="334" width="744" height="50" rx="8"/>')
    b.append('  <text class="monob" x="44" y="364">Exact Formula:  max(tasks.len(),  (maxFreq - 1) * (n + 1) + maxCount)</text>')

    write_pair(
        "ch11_task_scheduler_trace",
        H,
        "Task Scheduler: Frame Geometry and Saturation Regimes",
        "Computing minimum intervals in O(n) via max-frequency frame width and tail count",
        b,
    )


def main():
    gen_jump_game_ii_trace()
    gen_meeting_rooms_ii_trace()
    gen_refueling_stops_trace()
    gen_non_overlapping_intervals_trace()
    gen_task_scheduler_trace()
    print("Generated 5 secondary Light + Dark SVG pairs for Chapter 11.")


if __name__ == "__main__":
    main()
