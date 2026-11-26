# Engineering and Implementation Standards

This specification defines the mechanical, structural, and stylistic invariants enforced across all five programming languages in this monograph. Consistent contracts reduce cognitive load when comparing implementations across Kotlin, Java, C++20, typed Python, and Rust.

## 1. Memory Layout and Control Flow

1. **Contiguous Storage by Default.** Prefer contiguous containers (`Vec<T>` in Rust, `std::vector<T>` in C++20, `IntArray` or `ArrayList` in Kotlin and Java, `list` in Python) over pointer-linked structures unless constant-time interior splicing is required by the algorithmic contract.
2. **Flat Control Flow.** Favor guard clauses and early returns over deeply nested conditional blocks. Keep loop invariants explicit at the top of each iteration.
3. **Overflow-Safe Arithmetic.** Compute midpoints as `left + (right - left) / 2` rather than `(left + right) / 2`. Widen accumulators to 64-bit integers (`Long`, `long`, `long long`, `i64`) whenever intermediate products or sums may exceed $2^{31} - 1$.

## 2. Explicit API Contracts

Every public function and method in this monograph specifies its interface contract prior to execution:

- **Preconditions and Input Domain:** Element bounds, sortedness assumptions, and emptiness guarantees.
- **Parameter and Return Annotations:** Concise `@param` / `@return` or doc-comment contracts documenting units and sentinel return values.
- **Null and Option Safety:** Use explicit `Option<T>` in Rust, nullable types with safe calls (`?.`, `?:`) in Kotlin, `Optional` annotations in Python, and explicit null checks in Java and C++.

## 3. Idiomatic Rust and Arena-Based Data Structures

Rust implementations in this monograph follow concise, idiomatic systems conventions:

- Prefer combinators (`is_some_and`, `map_or`, `get_or_insert`, `and_then`, iterator adapters) and `?` propagation over verbose nested `match` blocks or unchecked `.unwrap()` calls.
- Keep helper methods small, flat, and single-purpose (for example, separating `detach`, `push_front`, and `evict` in an `LruCache`).
- For pointer-linked structures (linked lists, trees, tries, and intrusive caches), provide two adjacent Rust tabs:
  1. **Rust (Idiomatic):** A flat arena backed by `Vec<Node>` indexed with `type NodeIndex = usize` and `Option<NodeIndex>`, eliminating `Rc<RefCell<T>>` runtime borrow overhead.
  2. **Rust (LeetCode):** The standard platform signature (`Option<Box<ListNode>>` or `Option<Rc<RefCell<TreeNode>>>`), written as concisely as the signature permits.

## 4. Language-Specific Verification Matrix

| Language | Standard / Toolchain | Type & Contract Discipline |
|---|---|---|
| **Kotlin** | JVM Kotlin (`kotlinc`) | Immutable `val` by default, explicit parameter types, non-null contracts |
| **Java** | OpenJDK (`javac`) | Explicit generic types, `long` widening for sums, clean class encapsulation |
| **C++20** | `g++ -std=c++20` | `const` references, `std::vector`/`std::deque`/`std::unordered_map`, zero raw owning pointers outside platform `ListNode`/`TreeNode` |
| **Python** | Python 3 (`python3`) | Full PEP 484 type annotations (`list[int]`, `Optional[ListNode]`) on every signature |
| **Rust** | Rust 2021/2024 (`rustc`) | Concise iterators, guard clauses, dual Arena + LeetCode tabs for pointer structures |

<div class="callout note">
<span class="label">Verification Discipline</span>

All code listings in this monograph are checked against local compilers (`kotlinc`, `javac`, `g++`, `python3`, `rustc`) through the automated verification harness in `tools/verify_all_code.py`.

</div>
