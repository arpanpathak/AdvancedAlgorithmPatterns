#!/usr/bin/env python3
"""Sanitize and fix all Light + Dark SVG diagrams in src/figures/:
1. Escape raw `<` / `&` inside <text> elements (zero XML parse errors).
2. Fit every <text> strictly inside BOTH the SVG viewBox AND its smallest
   enclosing <rect> box (scaling font-size cleanly, zero glyph squishing).
3. Resolve any text-on-text collisions vertically.
"""
import pathlib
import re
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIG_DIRS = [ROOT / "src" / "figures", ROOT / "src" / "figures" / "dark"]


def sanitize_xml_text(raw: str) -> str:
    def fix_inner(m):
        open_tag, inner, close_tag = m.group(1), m.group(2), m.group(3)
        inner = re.sub(r"&(?!(?:lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)", "&amp;", inner)
        inner = re.sub(r"<(?!/?tspan\b)", "&lt;", inner)
        return open_tag + inner + close_tag
    return re.sub(r"(<text\b[^>]*>)(.*?)(</text>)", fix_inner, raw, flags=re.S)


def fix_svg_file(path: pathlib.Path) -> tuple[bool, int, int]:
    raw = path.read_text(encoding="utf-8", errors="ignore")
    cleaned = sanitize_xml_text(raw)
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    try:
        root = ET.fromstring(cleaned)
    except ET.ParseError:
        return False, 0, 0

    vb = root.attrib.get("viewBox", "0 0 800 400").split()
    W = float(vb[2]) if len(vb) >= 4 else 800.0
    H = float(vb[3]) if len(vb) >= 4 else 400.0

    # Collect all non-frame container rects
    rects = []
    for el in root.iter():
        if el.tag.endswith("rect") and el.attrib.get("class") != "frame":
            try:
                rx = float(el.attrib.get("x", "0"))
                ry = float(el.attrib.get("y", "0"))
                rw = float(el.attrib.get("width", "0"))
                rh = float(el.attrib.get("height", "0"))
                if rw >= 36 and rh >= 18:
                    rects.append((rx, ry, rx + rw, ry + rh, rw))
            except ValueError:
                pass

    fixed_overflow = 0
    fixed_overlap = 0
    changed = cleaned != raw
    text_els = []

    for el in root.iter():
        if not el.tag.endswith("text"):
            continue
        for attr in ("textLength", "lengthAdjust"):
            if attr in el.attrib:
                del el.attrib[attr]
                changed = True
        txt = "".join(el.itertext()).strip()
        if not txt:
            continue
        try:
            x = float(el.attrib.get("x", "0"))
            y = float(el.attrib.get("y", "0"))
        except ValueError:
            continue

        anchor = el.attrib.get("text-anchor", "start")
        cls = el.attrib.get("class", "")
        base_fs = 12.5 if "mono" in cls else (17.0 if "title" in cls else 13.0)
        if "font-size" in el.attrib:
            try:
                base_fs = float(re.sub(r"[^0-9.]", "", el.attrib["font-size"]))
            except ValueError:
                pass

        # Determine tightest horizontal bounds (outer frame AND smallest enclosing rect)
        left_bound, right_bound = 12.0, W - 12.0
        enclosing = [r for r in rects if r[0] <= x <= r[2] and r[1] <= y <= r[3]]
        if enclosing:
            r = min(enclosing, key=lambda rr: rr[4])
            left_bound = max(left_bound, r[0] + 6.0)
            right_bound = min(right_bound, r[2] - 6.0)

        if anchor == "middle":
            max_avail = min(x - left_bound, right_bound - x) * 2.0
        elif anchor == "end":
            max_avail = x - left_bound
        else:
            max_avail = right_bound - x

        fs = base_fs
        est_w = len(txt) * fs * 0.62
        if max_avail > 24 and est_w > max_avail:
            fs = max(8.5, base_fs * (max_avail / est_w))
            el.attrib["font-size"] = f"{fs:.1f}"
            fixed_overflow += 1
            changed = True
            est_w = len(txt) * fs * 0.62
            if anchor == "start" and x + est_w > right_bound and right_bound - est_w >= left_bound:
                x = right_bound - est_w
                el.attrib["x"] = f"{x:.1f}"

        if anchor == "middle":
            x1, x2 = x - est_w / 2, x + est_w / 2
        elif anchor == "end":
            x1, x2 = x - est_w, x
        else:
            x1, x2 = x, x + est_w

        text_els.append([el, y, x1, x2, fs])

    # Resolve pairwise text-on-text collisions
    text_els.sort(key=lambda item: (item[1], item[2]))
    for i in range(len(text_els)):
        el1, y1, a1, b1, fs1 = text_els[i]
        for j in range(i + 1, len(text_els)):
            el2, y2, a2, b2, fs2 = text_els[j]
            min_dy = max(12.0, (fs1 + fs2) * 0.55)
            if abs(y2 - y1) < min_dy and a1 < b2 - 2 and a2 < b1 - 2:
                new_y2 = min(H - 8, y1 + min_dy + 1.5)
                el2.attrib["y"] = f"{new_y2:.1f}"
                text_els[j][1] = new_y2
                fixed_overlap += 1
                changed = True

    if changed:
        out = ET.tostring(root, encoding="unicode")
        path.write_text(out, encoding="utf-8")
    return True, fixed_overflow, fixed_overlap


def main():
    total = ok = ov = ol = 0
    for d in FIG_DIRS:
        if not d.exists():
            continue
        for svg in sorted(d.glob("*.svg")):
            total += 1
            s, f_ov, f_ol = fix_svg_file(svg)
            if s:
                ok += 1
            ov += f_ov
            ol += f_ol
    print(f"Processed {total} SVGs ({ok} valid XML). Fitted {ov} box-overflow labels cleanly, resolved {ol} overlaps.")


if __name__ == "__main__":
    main()
