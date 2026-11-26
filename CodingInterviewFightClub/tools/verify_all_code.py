#!/usr/bin/env python3
"""Parallel 5-language compiler/syntax verifier for Advanced Algorithmic Patterns.

Extracts every Kotlin, Java, C++20, Python, and Rust code block across src/
and validates syntax / compilation with minimal platform harnesses (ListNode,
TreeNode, Node, Solution, standard collections).
"""
import ast
import concurrent.futures
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"

RUST_PRELUDE = """#![allow(dead_code, unused_imports, unused_variables, unused_mut, non_snake_case, clippy::all)]
mod __prelude {
    pub use std::cell::RefCell;
    pub use std::cmp::{Ordering, Reverse};
    pub use std::collections::{BTreeMap, BTreeSet, BinaryHeap, HashMap, HashSet, VecDeque};
    pub use std::rc::Rc;

    #[derive(PartialEq, Eq, Clone, Debug)]
    pub struct ListNode {
        pub val: i32,
        pub next: Option<Box<ListNode>>,
    }
    impl ListNode {
        #[inline]
        pub fn new(val: i32) -> Self { Self { next: None, val } }
    }

    #[derive(Debug, PartialEq, Eq)]
    pub struct TreeNode {
        pub val: i32,
        pub left: Option<Rc<RefCell<TreeNode>>>,
        pub right: Option<Rc<RefCell<TreeNode>>>,
    }
    impl TreeNode {
        #[inline]
        pub fn new(val: i32) -> Self { Self { val, left: None, right: None } }
    }

    pub struct Solution;
}
use __prelude::*;
"""

CPP_PRELUDE = """#include <algorithm>
#include <array>
#include <bitset>
#include <climits>
#include <cmath>
#include <cstdint>
#include <deque>
#include <functional>
#include <iostream>
#include <limits>
#include <list>
#include <map>
#include <numeric>
#include <queue>
#include <set>
#include <sstream>
#include <stack>
#include <string>
#include <tuple>
#include <unordered_map>
#include <unordered_set>
#include <utility>
#include <vector>
using namespace std;

struct ListNode {
    int val;
    ListNode *next;
    ListNode() : val(0), next(nullptr) {}
    ListNode(int x) : val(x), next(nullptr) {}
    ListNode(int x, ListNode *next) : val(x), next(next) {}
};

struct TreeNode {
    int val;
    TreeNode *left;
    TreeNode *right;
    TreeNode() : val(0), left(nullptr), right(nullptr) {}
    TreeNode(int x) : val(x), left(nullptr), right(nullptr) {}
    TreeNode(int x, TreeNode *left, TreeNode *right) : val(x), left(left), right(right) {}
};
"""


def extract_blocks(md_path: pathlib.Path):
    txt = md_path.read_text(encoding="utf-8", errors="ignore")
    blocks = []
    for idx, m in enumerate(re.finditer(r"```(kotlin|java|cpp|python|rust)\n(.*?)```", txt, re.S)):
        lang = m.group(1)
        code = m.group(2)
        blocks.append((str(md_path.relative_to(SRC)), idx, lang, code))
    return blocks


def check_python(item):
    rel, idx, _, code = item
    try:
        ast.parse(code)
        return (rel, idx, "python", True, "")
    except SyntaxError as e:
        return (rel, idx, "python", False, f"line {e.lineno}: {e.msg}")


def check_rust(item, tmpdir: pathlib.Path):
    rel, idx, _, code = item
    src = RUST_PRELUDE + "\n" + code
    safe = rel.replace("/", "_").replace(".", "_")
    rs_file = tmpdir / f"{safe}_{idx}.rs"
    out_file = tmpdir / f"{safe}_{idx}.rlib"
    rs_file.write_text(src, encoding="utf-8")
    p = subprocess.run(
        ["rustc", "--edition=2021", "--crate-type=lib", "--emit=metadata", str(rs_file), "-o", str(out_file)],
        capture_output=True, text=True, timeout=15
    )
    if p.returncode == 0:
        return (rel, idx, "rust", True, "")
    first_err = next((ln for ln in p.stderr.splitlines() if "error" in ln), p.stderr[:180])
    return (rel, idx, "rust", False, first_err)


def check_cpp(item, tmpdir: pathlib.Path):
    rel, idx, _, code = item
    prelude = CPP_PRELUDE
    if "struct ListNode" in code:
        prelude = re.sub(r"struct ListNode \{.*?\};", "", prelude, flags=re.S)
    if "struct TreeNode" in code:
        prelude = re.sub(r"struct TreeNode \{.*?\};", "", prelude, flags=re.S)
    safe = rel.replace("/", "_").replace(".", "_")
    cpp_file = tmpdir / f"{safe}_{idx}.cpp"
    cpp_file.write_text(prelude + "\n" + code, encoding="utf-8")
    p = subprocess.run(
        ["g++", "-std=c++20", "-fsyntax-only", "-Wno-everything", str(cpp_file)],
        capture_output=True, text=True, timeout=15
    )
    if p.returncode == 0:
        return (rel, idx, "cpp", True, "")
    first_err = next((ln for ln in p.stderr.splitlines() if "error:" in ln), p.stderr[:180])
    return (rel, idx, "cpp", False, first_err)


def check_java(item, tmpdir: pathlib.Path):
    rel, idx, _, code = item
    # Extract public class name if any
    m = re.search(r"public\s+class\s+(\w+)", code)
    cls_name = m.group(1) if m else f"Sol_{idx}"
    safe = rel.replace("/", "_").replace(".", "_")
    sub = tmpdir / f"java_{safe}_{idx}"
    sub.mkdir(parents=True, exist_ok=True)
    imports = "import java.util.*;\n"
    stubs = ""
    if "class ListNode" not in code:
        stubs += "\nclass ListNode { int val; ListNode next; ListNode(){} ListNode(int v){val=v;} ListNode(int v, ListNode n){val=v;next=n;} }\n"
    if "class TreeNode" not in code:
        stubs += "class TreeNode { int val; TreeNode left, right; TreeNode(){} TreeNode(int v){val=v;} TreeNode(int v, TreeNode l, TreeNode r){val=v;left=l;right=r;} }\n"
    body = code
    if not re.search(r"\bclass\s+", code):
        body = f"public class {cls_name} {{\n{code}\n}}\n"
    java_file = sub / f"{cls_name}.java"
    java_file.write_text(imports + body + stubs, encoding="utf-8")
    p = subprocess.run(["javac", "-d", str(sub), str(java_file)], capture_output=True, text=True, timeout=15)
    if p.returncode == 0:
        return (rel, idx, "java", True, "")
    first_err = next((ln for ln in p.stderr.splitlines() if "error:" in ln), p.stderr[:180])
    return (rel, idx, "java", False, first_err)


def check_kotlin(item, tmpdir: pathlib.Path):
    rel, idx, _, code = item
    safe = rel.replace("/", "_").replace(".", "_")
    kt_file = tmpdir / f"kt_{safe}_{idx}.kt"
    jar_file = tmpdir / f"kt_{safe}_{idx}.jar"
    stubs = ""
    if "class ListNode" not in code and "ListNode" in code:
        stubs += "class ListNode(var `val`: Int) { var next: ListNode? = null }\n"
    if "class TreeNode" not in code and "TreeNode" in code:
        stubs += "class TreeNode(var `val`: Int) { var left: TreeNode? = null; var right: TreeNode? = null }\n"
    kt_file.write_text(stubs + "\n" + code, encoding="utf-8")
    p = subprocess.run(["kotlinc", str(kt_file), "-d", str(jar_file)], capture_output=True, text=True, timeout=30)
    if p.returncode == 0:
        return (rel, idx, "kotlin", True, "")
    first_err = next((ln for ln in p.stderr.splitlines() if "error:" in ln), p.stderr[:180])
    return (rel, idx, "kotlin", False, first_err)


def main():
    target_langs = set(sys.argv[1:]) if len(sys.argv) > 1 else {"python", "rust", "cpp", "java", "kotlin"}
    all_blocks = []
    for md in sorted(SRC.rglob("*.md")):
        if md.name in {"SUMMARY.md", "appendix-repo-coverage-index.md"}:
            continue
        all_blocks.extend(extract_blocks(md))

    by_lang = {l: [b for b in all_blocks if b[2] == l] for l in target_langs}
    summary = {}
    failures = {}

    with tempfile.TemporaryDirectory(prefix="aap_verify_") as td:
        tmpdir = pathlib.Path(td)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            for lang in sorted(target_langs):
                items = by_lang.get(lang, [])
                if lang == "python":
                    res = list(ex.map(check_python, items))
                elif lang == "rust":
                    res = list(ex.map(lambda it: check_rust(it, tmpdir), items))
                elif lang == "cpp":
                    res = list(ex.map(lambda it: check_cpp(it, tmpdir), items))
                elif lang == "java":
                    res = list(ex.map(lambda it: check_java(it, tmpdir), items))
                elif lang == "kotlin":
                    res = list(ex.map(lambda it: check_kotlin(it, tmpdir), items))
                else:
                    continue
                ok = sum(1 for r in res if r[3])
                bad = [r for r in res if not r[3]]
                summary[lang] = {"total": len(res), "passed": ok, "failed": len(bad)}
                failures[lang] = bad[:25]
                print(f"[{lang}] {ok}/{len(res)} passed ({len(bad)} failed)")
                for r in bad[:10]:
                    print(f"  FAIL {r[0]} #{r[1]}: {r[4]}")

    report = ROOT / "tools" / "verify_report.json"
    report.write_text(json.dumps({"summary": summary, "failures": failures}, indent=2), encoding="utf-8")
    print(f"Saved report to {report}")


if __name__ == "__main__":
    main()
