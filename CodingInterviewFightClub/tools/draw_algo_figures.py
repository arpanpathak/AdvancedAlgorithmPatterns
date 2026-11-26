#!/usr/bin/env python3
"""Generate rich, hand-holding, multi-step Intermediate State & Array Diagrams
(paired Light + Dark Material Design SVGs) for every pattern primer and every
algorithm page in *Advanced Algorithmic Patterns*.

Each diagram parses the page's actual concrete Example inputs/outputs AND its
step-by-step Dry Run / Execution Trace to visualize:
  1. Initial concrete array / structure layout with indices and pointers.
  2. Step-by-step intermediate state progression (Step 1 -> Step 2 -> ... -> Final)
     with decision transitions and highlighted state mutations.
  3. Converged output state, governing invariant, and Time/Space bounds.
"""
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT_LIGHT = SRC / "figures"
OUT_DARK = SRC / "figures" / "dark"
OUT_LIGHT.mkdir(parents=True, exist_ok=True)
OUT_DARK.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "tools"))
import figkit

W = 800


def clean_tex(s: str) -> str:
    s = re.sub(r"\\text\{([^}]*)\}", r"\1", s)
    for old, new in [
        ("\\cdot", "·"), ("\\log", "log"), ("\\max", "max"), ("\\min", "min"),
        ("\\alpha", "α"), ("\\le", "<="), ("\\ge", ">="), ("\\to", "->"),
        ("\\rightarrow", "->"), ("\\infty", "inf"), ("\\", ""), ("{", ""), ("}", ""),
    ]:
        s = s.replace(old, new)
    return re.sub(r"\s+", " ", s).strip()


def extract_section(txt: str, header_re: str) -> str:
    m = re.search(header_re, txt, re.M | re.I)
    if not m:
        return ""
    rest = txt[m.end():]
    nxt = re.search(r"^##\s+", rest, re.M)
    return rest[:nxt.start()] if nxt else rest


def parse_page_meta(md_path: Path) -> dict:
    txt = md_path.read_text(encoding="utf-8", errors="ignore")
    title_m = re.search(r"^#\s+(.+)$", txt, re.M)
    title = title_m.group(1).strip() if title_m else md_path.stem.replace("-", " ").title()
    title = re.sub(r"^\d+\.\d+\s+", "", title)

    pat_m = re.search(r"\*\*Pattern:\*\*\s*([^\n·|]+)", txt)
    pattern = pat_m.group(1).strip() if pat_m else "Algorithmic Invariant"

    # Extract concrete Example input / output
    ex_sec = extract_section(txt, r"^##\s+Examples?")
    inp_m = re.search(r"Input:\s*([^\n]+)", ex_sec or txt)
    out_m = re.search(r"Output:\s*([^\n]+)", ex_sec or txt)
    inp = inp_m.group(1).strip()[:68] if inp_m else ""
    out = out_m.group(1).strip()[:52] if out_m else ""

    # Extract numeric or string array from Examples / Problem
    arr_m = re.search(r"\[(-?\d+(?:\s*,\s*-?\d+){1,9})\]", ex_sec or txt)
    nums = [x.strip() for x in arr_m.group(1).split(",")][:8] if arr_m else []

    # Extract step-by-step intermediate states from Dry Run / Execution Trace
    dry_sec = extract_section(txt, r"^##\s+(?:Dry\s*[Rr]un|Execution\s*Trace|Step-by-Step)")
    steps: list[str] = []
    # Prefer fenced trace block lines inside dry run
    code_m = re.search(r"```[^\n]*\n(.*?)```", dry_sec, re.S)
    if code_m:
        for ln in code_m.group(1).splitlines():
            s = ln.strip()
            if not s or set(s) <= set("-=+| ") or s.startswith("#"):
                continue
            steps.append(s)
    else:
        # Check markdown table rows inside dry run
        for ln in dry_sec.splitlines():
            s = ln.strip()
            if s.startswith("|") and not re.match(r"^\|\s*[-:]+", s):
                cells = [c.strip() for c in s.strip("|").split("|")]
                if len(cells) >= 2 and not re.match(r"^(step|iter|i|index|speed|input)$", cells[0], re.I):
                    steps.append("  |  ".join(cells[:5]))
        if not steps:
            # Check numbered/bulleted steps inside dry run
            for ln in dry_sec.splitlines():
                s = re.sub(r"^[-*\d.)]+\s+", "", ln.strip())
                if len(s) >= 12 and ("=" in s or "->" in s or "→" in s or "[" in s):
                    steps.append(re.sub(r"[`*]", "", s))

    # Deduplicate / trim to 5 crisp intermediate progression steps
    if len(steps) > 5:
        picked = [steps[0], steps[1], steps[len(steps) // 2], steps[-2], steps[-1]]
        steps = picked

    # Extract Time / Space O(...)
    time_matches = re.findall(r"T\([^)]*\)\s*=\s*([^\n$]+)|Time[^O\n]*?(O\([^)$\n]+\))", txt)
    space_matches = re.findall(r"S\([^)]*\)\s*=\s*([^\n$]+)|Space[^O\n]*?(O\([^)$\n]+\))", txt)
    t_str = clean_tex((time_matches[-1][0] or time_matches[-1][1])) if time_matches else ""
    s_str = clean_tex((space_matches[-1][0] or space_matches[-1][1])) if space_matches else ""

    return {
        "title": title[:54],
        "pattern": pattern[:50],
        "inp": inp,
        "out": out,
        "nums": nums,
        "steps": steps,
        "time": t_str[:32],
        "space": s_str[:28],
    }


def render_svg(theme: dict, height: int, title: str, subtitle: str, body: list[str]) -> str:
    t = dict(theme)
    if t.get("is_dark"):
        t["frame_fill"] = "#121724"
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
        f'shape-rendering="geometricPrecision" text-rendering="geometricPrecision" role="img" aria-label="{escape(title)}">',
        figkit.style(t),
        f'  <rect class="frame" x="1" y="1" width="{W-2}" height="{height-2}" rx="12"/>',
        f'  <text class="title" x="28" y="34">{escape(title)}</text>',
        f'  <text class="sub" x="28" y="54">{escape(subtitle)}</text>',
        f'  <line class="hair" x1="28" y1="66" x2="{W-28}" y2="66"/>',
    ]
    parts.extend(body)
    parts.append("</svg>")
    return "\n".join(parts)


def draw_array_strip(b: list[str], vals: list[str], y: int, label: str, hi_indices: set[int], ptr_labels: dict[int, tuple[str, str]]):
    n = min(len(vals), 8)
    bw = min(76, (W - 96 - (n - 1) * 8) // max(n, 1))
    sx = (W - (n * bw + (n - 1) * 8)) // 2
    b.append(f'  <text class="monob t-blue" x="28" y="{y - 26}">{escape(label)}</text>')
    for i in range(n):
        x = sx + i * (bw + 8)
        cls = "c-teal" if i in hi_indices else "c-blue"
        b.append(f'  <rect class="{cls}" x="{x}" y="{y}" width="{bw}" height="40" rx="7"/>')
        b.append(f'  <text class="monob" x="{x + bw/2:.0f}" y="{y + 25}" text-anchor="middle">{escape(vals[i][:8])}</text>')
        b.append(f'  <text class="small muted" x="{x + bw/2:.0f}" y="{y + 54}" text-anchor="middle">[{i}]</text>')
        if i in ptr_labels:
            ptxt, tcls = ptr_labels[i]
            b.append(f'  <text class="monob {tcls}" x="{x + bw/2:.0f}" y="{y - 6}" text-anchor="middle">{escape(ptxt)}</text>')


def draw_step_progression(b: list[str], steps: list[str], start_y: int) -> int:
    b.append(f'  <text class="monob t-teal" x="28" y="{start_y}">Step-by-Step Intermediate State Progression</text>')
    y = start_y + 12
    tones = [("c-blue", "t-blue"), ("c-purple", "t-purple"), ("c-amber", "t-amber"), ("c-teal", "t-teal"), ("m-teal", "t-teal")]
    for idx, st in enumerate(steps):
        ccls, tcls = tones[min(idx, len(tones) - 1)]
        if idx == len(steps) - 1:
            ccls, tcls = "c-teal", "t-teal"
        badge = f"Step {idx + 1}" if idx < len(steps) - 1 else "Final"
        # Clean line for crisp monospace rendering
        clean_st = st.replace("→", "->").replace("✓", "[OK]").replace("✗", "[X]")
        if len(clean_st) > 76:
            clean_st = clean_st[:73] + "..."
        b.append(f'  <rect class="{ccls}" x="28" y="{y}" width="{W - 56}" height="34" rx="7"/>')
        b.append(f'  <rect class="card" x="36" y="{y + 6}" width="64" height="22" rx="5"/>')
        b.append(f'  <text class="monob {tcls}" x="68" y="{y + 21}" text-anchor="middle">{badge}</text>')
        b.append(f'  <text class="mono" x="112" y="{y + 21}">{escape(clean_st)}</text>')
        if idx < len(steps) - 1:
            b.append(f'  <line class="w-wire" x1="68" y1="{y + 34}" x2="68" y2="{y + 42}" stroke-width="1.8"/>')
        y += 42
    return y


def default_steps_for_chapter(chapter: str, meta: dict) -> list[str]:
    vals = meta["nums"] if len(meta["nums"]) >= 3 else ["2", "4", "6", "8", "10"]
    if chapter == "ch01-binary-search":
        return [
            f"Init: L=0, R={len(vals)-1}  |  search domain [{vals[0]} .. {vals[-1]}]",
            f"Probe mid={(len(vals)-1)//2}: evaluate monotone predicate P(mid)",
            "Narrow half: if P(mid) is true -> R = mid, else -> L = mid + 1",
            "Converge: L == R locates exact boundary in O(log n) probes",
        ]
    if chapter == "ch02-dynamic-programming":
        return [
            "Base case: initialize dp[0] = identity value for empty subproblem",
            f"Transition i=1: compute dp[1] from direct predecessors in DAG",
            "Transition i=2..k: combine optimal substructure across choices",
            "Result: dp[n] holds global optimum (rolling array reduces space)",
        ]
    if chapter == "ch04-linked-lists":
        return [
            f"Init: sentinel dummy -> head={vals[0]}, prev=None, curr=0 (arena idx)",
            f"Step: inspect node[{vals[0]}], save next index before rewiring link",
            "Advance: shift pointers/indices monotonically without losing tail",
            "Done: return dummy.next (or arena head index) in O(n) time",
        ]
    if chapter in {"ch05-trees", "ch13-tries"}:
        return [
            f"Descend: start at root={vals[0]} (arena idx 0), push frame on call stack",
            "Recurse left/right children while maintaining subtree invariant",
            "Combine: merge child results (height, sum, bounds) at current node",
            "Return: root yields final answer after visiting every node once",
        ]
    if chapter in {"ch06-graphs", "ch17-advanced-graphs"}:
        return [
            "Init: mark source visited, enqueue/push (cost=0, node=start)",
            "Expand frontier: pop next node, relax all outgoing edges (u -> v)",
            "Update state: skip stale/visited states, push improved neighbors",
            "Converge: frontier empty -> optimal distance/order finalized",
        ]
    if chapter == "ch15-sliding-window":
        return [
            f"Init: L=0, window=[] over [{', '.join(vals[:5])}]",
            "Expand R: admit nums[R], update window frequency/deque invariant",
            "Contract L: while constraint violated, evict nums[L] and L += 1",
            "Record: update best window length/value at each valid [L..R]",
        ]
    if chapter == "ch18-design-caches":
        return [
            "Lookup: HashMap<Key, NodeIndex> resolves slot idx in O(1)",
            "Detach: unlink nodes[idx] using prev/next Option<NodeIndex>",
            "Promote: push_front(idx) to MRU head; update head/tail handles",
            "Evict (if full): detach tail slot, remove key, reuse arena index",
        ]
    return [
        f"Init: input {meta['inp'][:44] or ', '.join(vals[:5])}",
        f"Step 1: establish invariant ({meta['pattern'][:36]})",
        "Step 2: advance state monotonically and prune redundant work",
        f"Output: {meta['out'][:44] or 'converged optimal result'}",
    ]


def draw_body(chapter: str, meta: dict) -> tuple[int, list[str]]:
    b: list[str] = []
    vals = meta["nums"] if len(meta["nums"]) >= 3 else ["3", "6", "7", "11", "15"]
    steps = meta["steps"] if len(meta["steps"]) >= 2 else default_steps_for_chapter(chapter, meta)

    # Top Visual Anchor: Concrete Input / Structure Strip (y = 84..154)
    if chapter == "ch04-linked-lists":
        n = min(len(vals), 5)
        b.append('  <text class="monob t-blue" x="28" y="88">Concrete Input Layout (Pointer Chain &amp; Contiguous Arena Vec&lt;Node&gt;)</text>')
        for i in range(n):
            x = 28 + i * 150
            nxt = str(i + 1) if i < n - 1 else "None"
            b.append(f'  <rect class="c-teal" x="{x}" y="98" width="124" height="44" rx="7"/>')
            b.append(f'  <text class="monob" x="{x+62}" y="117" text-anchor="middle">[{i}] val={escape(vals[i])}</text>')
            b.append(f'  <text class="small muted" x="{x+62}" y="134" text-anchor="middle">next: {nxt}</text>')
            if i < n - 1:
                b.append(f'  <line class="w-teal" x1="{x+124}" y1="120" x2="{x+150}" y2="120" stroke-width="2"/>')
        next_y = 168
    elif chapter == "ch18-design-caches":
        b.append('  <text class="monob t-blue" x="28" y="88">Composite Architecture: O(1) HashMap Index -&gt; Intrusive Arena Vec&lt;Node&gt;</text>')
        b.append('  <rect class="c-blue" x="28" y="98" width="230" height="52" rx="8"/>')
        b.append('  <text class="monob t-blue" x="143" y="120" text-anchor="middle">HashMap&lt;Key, NodeIndex&gt;</text>')
        b.append('  <text class="small muted" x="143" y="138" text-anchor="middle">key -&gt; arena slot in O(1)</text>')
        b.append('  <line class="w-purple" x1="258" y1="124" x2="306" y2="124" stroke-width="2.2"/>')
        b.append('  <rect class="c-teal" x="306" y="98" width="466" height="52" rx="8"/>')
        b.append('  <text class="monob t-teal" x="539" y="120" text-anchor="middle">Arena Vec&lt;Node&gt;: [0] MRU &lt;-&gt; [1] &lt;-&gt; [2] LRU</text>')
        b.append('  <text class="small muted" x="539" y="138" text-anchor="middle">prev / next: Option&lt;usize&gt; | zero Rc&lt;RefCell&gt; overhead</text>')
        next_y = 176
    else:
        n = min(len(vals), 8)
        if chapter == "ch01-binary-search":
            ptrs = {0: ("L", "t-blue"), n // 2: ("mid", "t-teal"), n - 1: ("R", "t-blue")}
            hi = set(range(n // 2, n))
            lbl = f"Input / Search Domain ({meta['inp'][:48]})" if meta["inp"] else "Concrete Search Domain [L .. R]"
        elif chapter == "ch15-sliding-window":
            ptrs = {0: ("L->", "t-blue"), min(2, n - 1): ("R->", "t-teal")}
            hi = set(range(0, min(3, n)))
            lbl = f"Sliding Window Input ({meta['inp'][:48]})" if meta["inp"] else "Concrete Window Array [L .. R]"
        else:
            ptrs = {0: ("start", "t-blue"), n - 1: ("end", "t-teal")}
            hi = {0, n - 1}
            lbl = f"Concrete Input State ({meta['inp'][:52]})" if meta["inp"] else "Concrete Indexed State Array"
        draw_array_strip(b, vals, 116, lbl, hi, ptrs)
        next_y = 194

    # Middle Hand-Holding Step-by-Step Intermediate State Progression
    end_y = draw_step_progression(b, steps, next_y)

    # Bottom Converged Output & Complexity Bar
    bar_y = end_y + 8
    b.append(f'  <rect class="c-purple" x="28" y="{bar_y}" width="{W - 56}" height="44" rx="8"/>')
    out_txt = f"Output: {meta['out']}" if meta["out"] else f"Invariant: {meta['pattern']}"
    b.append(f'  <text class="monob t-purple" x="44" y="{bar_y + 19}">{escape(out_txt[:62])}</text>')
    cx = f"Time: {meta['time'] or 'Optimal'}   |   Space: {meta['space'] or 'Auxiliary bound'}"
    b.append(f'  <text class="mono muted" x="44" y="{bar_y + 36}">{escape(cx[:76])}</text>')
    return bar_y + 60, b


def main():
    count = 0
    for ch_dir in sorted(SRC.glob("ch*")):
        if not ch_dir.is_dir():
            continue
        chapter = ch_dir.name
        for md in sorted(ch_dir.glob("*.md")):
            if md.name == "index.md":
                continue
            meta = parse_page_meta(md)
            fig_id = f"{chapter[:4]}_{md.stem}".replace("-", "_")
            H, body = draw_body(chapter, meta)
            sub = f"Pattern: {meta['pattern']}" + (f"  |  Time: {meta['time']}" if meta["time"] else "")
            (OUT_LIGHT / f"{fig_id}.svg").write_text(
                render_svg(figkit.LIGHT, H, meta["title"], sub, body), encoding="utf-8"
            )
            (OUT_DARK / f"{fig_id}.svg").write_text(
                render_svg(figkit.DARK, H, meta["title"], sub, body), encoding="utf-8"
            )
            count += 1
    print(f"Generated {count} rich multi-step Light + Dark SVG figures in {OUT_LIGHT}")


if __name__ == "__main__":
    main()
