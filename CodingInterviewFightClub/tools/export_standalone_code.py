#!/usr/bin/env python3
"""Export all Java, C++20, Python, and Rust (Idiomatic + LeetCode) code listings
from CodingInterviewFightClub/src/ch*/*.md into standalone source directories:
  src/main/java/<chapter>/<slug>.java
  src/main/cpp/<chapter>/<slug>.cpp
  src/main/python/<chapter>/<slug>.py
  src/main/rust/<chapter>/<slug>.rs  (plus _arena.rs / _leetcode.rs for Dual Rust)
"""
import pathlib
import re

REPO = pathlib.Path("/Users/arpanpathak/Projects/data_science/CrackGoogle")
BOOK_SRC = REPO / "CodingInterviewFightClub" / "src"
OUT_BASE = REPO / "src" / "main"


def to_pascal(slug: str) -> str:
    return "".join(part.capitalize() for part in re.split(r"[^a-zA-Z0-9]+", slug) if part)


def main():
    counts = {"java": 0, "cpp": 0, "python": 0, "rust": 0}

    for ch_dir in sorted(BOOK_SRC.glob("ch*")):
        if not ch_dir.is_dir():
            continue
        ch_pkg = ch_dir.name.replace("-", "_")

        for md in sorted(ch_dir.glob("*.md")):
            if md.name in {"index.md", "pattern-primer.md"}:
                continue
            txt = md.read_text(encoding="utf-8", errors="ignore")
            slug = md.stem.replace("-", "_")
            blocks = re.findall(r"```(java|cpp|python|rust)\n(.*?)```", txt, re.S)
            by_lang: dict[str, list[str]] = {"java": [], "cpp": [], "python": [], "rust": []}
            for lang, code in blocks:
                by_lang[lang].append(code)

            # Java
            for i, code in enumerate(by_lang["java"]):
                cls_m = re.search(r"public\s+class\s+(\w+)", code)
                fname = (cls_m.group(1) if cls_m else to_pascal(md.stem)) + (f"_{i+1}" if i > 0 and not cls_m else "") + ".java"
                dest = OUT_BASE / "java" / ch_pkg / fname
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(code, encoding="utf-8")
                counts["java"] += 1

            # C++20
            for i, code in enumerate(by_lang["cpp"]):
                suffix = f"_{i+1}" if i > 0 else ""
                dest = OUT_BASE / "cpp" / ch_pkg / f"{slug}{suffix}.cpp"
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(code, encoding="utf-8")
                counts["cpp"] += 1

            # Python
            for i, code in enumerate(by_lang["python"]):
                suffix = f"_{i+1}" if i > 0 else ""
                dest = OUT_BASE / "python" / ch_pkg / f"{slug}{suffix}.py"
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(code, encoding="utf-8")
                counts["python"] += 1

            # Rust (supports Dual Arena + LeetCode cleanly)
            rust_blocks = by_lang["rust"]
            for i, code in enumerate(rust_blocks):
                first = code.lstrip().splitlines()[0] if code.strip() else ""
                if len(rust_blocks) >= 2 and re.search(r"idiomatic|arena|simplified", first, re.I):
                    fname = f"{slug}_arena.rs"
                elif len(rust_blocks) >= 2 and re.search(r"leetcode", first, re.I):
                    fname = f"{slug}_leetcode.rs"
                else:
                    suffix = f"_{i+1}" if i > 0 else ""
                    fname = f"{slug}{suffix}.rs"
                dest = OUT_BASE / "rust" / ch_pkg / fname
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(code, encoding="utf-8")
                counts["rust"] += 1

    print("Exported standalone source files:", counts, "Total:", sum(counts.values()))


if __name__ == "__main__":
    main()
