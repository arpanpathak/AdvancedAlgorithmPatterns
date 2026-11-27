#!/usr/bin/env python3
"""Add clean blank lines between logical groups in Rust, Java, C++, and Python
code blocks across src/ (never touching ```kotlin blocks).
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def format_block(lang: str, code: str) -> str:
    lines = code.splitlines()
    out: list[str] = []

    for i, ln in enumerate(lines):
        s = ln.strip()
        prev = out[-1].strip() if out else ""
        prev_indent = len(out[-1]) - len(out[-1].lstrip()) if out else 0
        cur_indent = len(ln) - len(ln.lstrip())

        need_blank = False
        if out and prev != "" and not prev.endswith("{") and not prev.endswith(":") and not prev.startswith("//") and not prev.startswith("#") and not prev.startswith("/*") and not prev.startswith("*"):
            # 1. Separate loop start from preceding initialization at same indent
            if cur_indent == prev_indent and re.match(r"^(while|for)\b", s):
                if not re.match(r"^(while|for|if|else)\b", prev):
                    need_blank = True
            # 2. Separate final return statement after a closing block '}'
            if prev == "}" and cur_indent == prev_indent and re.match(r"^(return\b|[a-zA-Z_]\w*(\.\w+\([^)]*\))*\s*$)", s):
                if not s.startswith("else") and not s.startswith("}"):
                    need_blank = True
            # 3. Separate sibling function/method definitions after '}'
            if prev == "}" and re.match(r"^(pub\s+)?(fn|def|private|public|protected)\b", s):
                need_blank = True
            # 4. Python: separate return after indented block dedent
            if lang == "python" and cur_indent < prev_indent and re.match(r"^(return\b|def\b)", s):
                need_blank = True

        if need_blank:
            out.append("")
        out.append(ln)

    # Collapse any triple+ blank lines into a single blank line
    res = "\n".join(out)
    res = re.sub(r"\n{3,}", "\n\n", res)
    return res + ("\n" if code.endswith("\n") else "")


def main():
    files_changed = 0
    for md in sorted(SRC.rglob("*.md")):
        if md.name in {"SUMMARY.md", "appendix-repo-coverage-index.md"}:
            continue
        txt = md.read_text(encoding="utf-8", errors="ignore")
        def repl(m):
            lang, body = m.group(1), m.group(2)
            return f"```{lang}\n{format_block(lang, body)}```"
        new_txt = re.sub(r"```(rust|java|cpp|python)\n(.*?)```", repl, txt, flags=re.S)
        if new_txt != txt:
            md.write_text(new_txt, encoding="utf-8")
            files_changed += 1
    print(f"Formatted logical-group blank lines in {files_changed} files (Kotlin untouched).")


if __name__ == "__main__":
    main()
