# Preface

> *"Algorithms + Data Structures = Programs."*
> **Niklaus Wirth** (1976)

---

## Why This Book Exists

Most algorithm guides hand out finished solutions and leave the reader to memorize them. That approach breaks down the moment a problem changes its constraints, combines two patterns, or asks for a proof of correctness under pressure.

Every problem in this book is derived from first principles before a single line of code appears:

- **Invariants before implementation.** Binary search depends on a monotone predicate; dynamic programming depends on a directed acyclic subproblem graph; monotonic stacks and deques depend on amortized elimination of dominated candidates. Once the invariant is clear, the code follows directly.
- **Boundary conditions and integer arithmetic.** Elementary algorithms fail at their edges. Donald Knuth noted that although binary search was first published in 1946, the first defect-free implementation did not appear until 1962, and a signed integer overflow in `(low + high) / 2` persisted in the standard Java library until 2006. Explicit loop invariants and overflow-safe bounds eliminate these bugs systematically.
- **Visual state models.** Every chapter opens with a geometric cover plate, and every algorithm pairs formal complexity analysis with Light and Dark Material Design vector diagrams showing how arrays, pointers, heaps, and tables evolve step by step.

---

## Five Languages and Dual Rust Representations

This book grew out of six years of algorithmic solutions written in Kotlin under [`src/main/kotlin/`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/tree/main/src/main/kotlin) (667 source files organized into 496 dedicated problem pages), expanded with verified implementations in **Java**, **C++20**, **typed Python**, and **Rust**.

Pointer-heavy data structures (linked lists, trees, tries, and intrusive caches) expose an important contrast in Rust:

- **Rust (Idiomatic / Arena):** Stores nodes in a contiguous `Vec<Node>` addressed by `Option<usize>` indices. This eliminates `Rc<RefCell<T>>` runtime borrow overhead, avoids heap pointer chasing, and reflects how production Rust systems code actually builds graphs, trees, and caches.
- **Rust (LeetCode):** Preserves the standard platform signatures (`Option<Box<ListNode>>`, `Option<Rc<RefCell<TreeNode>>>`) written as concisely as those types allow.

Wherever a problem operates on pointer-linked structures, both Rust tabs appear side by side so the reader can compare systems-oriented arena design against platform-compatible code directly.

---

## Reading Pathways

The 18 chapters are grouped by governing invariant rather than by arbitrary difficulty labels:

- **Core Foundations:** Chapters 1 through 6 (Binary Search, Dynamic Programming, Arrays and Two Pointers, Linked Lists, Trees, and Graphs).
- **Specialized Structures and Optimization:** Chapters 7 through 15 (Heaps, Monotonic Stacks, Strings, Hash Tables, Greedy Algorithms, Backtracking, Tries, Sorting, and Sliding Windows).
- **Systems-Adjacent Algorithms:** Chapters 16 through 18 (Bit Manipulation, Shortest Paths and Spanning Trees, and $O(1)$ Cache and Data Structure Design).

<div class="callout keyidea">
<span class="label">Verification Standard</span>

Every Kotlin listing links directly to its source file in the repository, and all five language implementations are checked against local compilers (`kotlinc`, `javac`, `g++ -std=c++20`, `python3`, and `rustc`).

</div>
