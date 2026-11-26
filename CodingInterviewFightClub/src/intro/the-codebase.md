# The Multi-Language Codebase

The algorithmic solutions in this monograph correspond directly to the reference Kotlin repository under `src/main/kotlin/`, expanded with verified implementations in Java, C++20, typed Python, and Rust.

## Repository Directory Map

```text
src/main/kotlin/
├── array/               # arrays, two pointers, intervals, matrices
├── backtracking/        # subsets, permutations, constraint satisfaction
├── binarysearch/        # monotone predicates, rotated arrays, medians
├── bitset/              # bitwise operations and masks
├── cache/               # LRU, LFU, and concurrent cache designs
├── disjointset/         # union-find with path compression and rank
├── dynamic_programming/ # 1D, 2D, interval, state-machine, and tree DP
├── graph/               # BFS, DFS, topological sort, shortest paths, MST, flow
├── greedy/              # interval scheduling, exchange-argument algorithms
├── grid/                # matrix traversals, islands, shortest-path search
├── heap/                # binary heaps, dual-heap medians, k-way merge
├── linkedlist/          # reversal, cycle detection, merging, cloning
├── math/                # number theory, combinatorics, arithmetic
├── quicksort/           # quickselect, partitioning, order statistics
├── sliding_window/      # fixed/variable windows, monotonic deques
├── stack/               # monotonic stacks, expression evaluation
├── string/              # KMP, Z-algorithm, rolling hashes, palindromes
├── tree/                # BST, segment trees, Fenwick trees, traversals
└── trie/                # prefix trees and word search automata
```

## Multi-Language Alignment

1. **Kotlin:** Derived from the repository's reference implementations with self-contained signatures and explicit parameter documentation.
2. **Java and C++20:** Structurally faithful translations preserving identical asymptotic bounds, overflow guards, and edge-case semantics.
3. **Typed Python:** Annotated with PEP 484 type hints (`list[int]`, `dict[int, int]`, `Optional[ListNode]`) to keep contracts explicit without runtime overhead.
4. **Rust (Idiomatic and LeetCode):** Every problem includes concise, idiomatic Rust. For pointer-linked structures (linked lists, trees, tries, and doubly-linked caches), the code tabs provide both a contiguous index-based arena implementation (`Vec<Node>` + `Option<usize>`) and the standard LeetCode `Option<Box<ListNode>>` / `Option<Rc<RefCell<TreeNode>>>` signature.
