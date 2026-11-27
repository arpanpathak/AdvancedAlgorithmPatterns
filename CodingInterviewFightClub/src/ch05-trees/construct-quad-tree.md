# 5.23 Construct Quad Tree

> **Source:** [`src/main/kotlin/geo/quadtree/ConstructQuadTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/geo/quadtree/ConstructQuadTree.kt)
> **Pattern:** recursive quadrant split · **Core page**

## The Problem

Given an $n \times n$ binary grid where $n$ is a power of $2$, construct its quad-tree representation. Each node represents a square subgrid: if all cells in the subgrid hold the same value, the node is a leaf storing that value; otherwise, it is an internal node partitioned into four equal quadrants (`topLeft`, `topRight`, `bottomLeft`, `bottomRight`).

- Constraints: $1 \le n \le 64$, with $n = 2^k$ for some integer $k \ge 0$.

## Examples

```
Example 1:
Input:  grid = [[0, 1], [1, 0]]
Output: Internal root (isLeaf = false) with four leaf children:
        topLeft = (isLeaf = true, val = false), topRight = (isLeaf = true, val = true),
        bottomLeft = (isLeaf = true, val = true), bottomRight = (isLeaf = true, val = false)
Explanation:
- The 2x2 grid contains both 0 and 1, so it is not uniform and splits into four 1x1 quadrants.
- Each 1x1 quadrant is uniform: (0,0)=0 -> false, (0,1)=1 -> true, (1,0)=1 -> true, (1,1)=0 -> false.

Example 2:
Input:  grid = [[1, 1], [1, 1]]
Output: Single leaf root (isLeaf = true, val = true) with all four child pointers null
Explanation:
- All four cells in the 2x2 grid hold the same value 1, so no subdivision is needed; a single leaf node represents the entire grid.
```

<figure>
<img src="../figures/ch05_construct_quad_tree.svg" alt="Construct Quad Tree diagram"/>
</figure>

## Intuition: Uniformity Test and Four-Way Decomposition

Consider the $2 \times 2$ example `grid = [[0, 1], [1, 0]]`. Starting at the top-left corner `(0, 0)` with side length `2`, the uniformity scan compares `(0, 0) = 0` against `(0, 1) = 1` and stops immediately upon detecting the mismatch. Because the square is mixed, the algorithm creates an internal node and splits the region into four $1 \times 1$ quadrants anchored at `(0, 0)`, `(0, 1)`, `(1, 0)`, and `(1, 1)`. Each $1 \times 1$ cell is uniform on its own, so the four recursive calls return leaf nodes storing `0`, `1`, `1`, and `0` without copying any submatrices.

**Why the baseline fails.** Explicitly copying an $n \times n$ grid (containing $n^2$ total cells) into four newly allocated $(n / 2) \times (n / 2)$ submatrices at each recursive step duplicates all $n^2$ cells across $\log_2 n$ recursion levels, incurring $\Theta(n^2 \log n)$ heap memory allocations and cache-unfriendly copying. Moreover, unconditionally subdividing every region down to $1 \times 1$ cells before merging allocates up to $\frac{4n^2 - 1}{3}$ nodes even when large blocks of the grid are homogeneous.

**Structural invariant.** Because the grid side length is a power of two ($n = 2^k$ for a non-negative integer $k$), every square region at recursion depth $d$ (with $d = 0$ at the full grid) has exact side length $s = n / 2^d$ and is uniquely addressed in-place by its top-left coordinate and side length `(row, col, size)`. If all $s^2$ entries in the half-open square $[row, row + s) \times [col, col + s)$ equal `grid[row][col]`, the region collapses immediately to a single leaf node; otherwise, setting `half = size / 2` partitions the square into four disjoint congruent quadrants:

```kotlin
fun construct(grid: Array<IntArray>): Node? {
    return buildTree(grid, 0, 0, grid.size)
}

fun buildTree(grid, row, col, size): Node {
    if (isUniform(grid, row, col, size)) {
        return Node(grid[row][col] == 1, true)     // leaf
    }

    val half = size / 2
    return Node(
        val = true, isLeaf = false,
        topLeft = buildTree(grid, row, col, half),
        topRight = buildTree(grid, row, col + half, half),
        bottomLeft = buildTree(grid, row + half, col, half),
        bottomRight = buildTree(grid, row + half, col + half, half)
    )
}
```

**Coordinate-frame representation.** Representing a subgrid by `(row, col, size)` avoids copying submatrices. The four quadrants begin at `(row, col)`, `(row, col + half)`, `(row + half, col)`, and `(row + half, col + half)`, extending the range-based reconstruction pattern from [Section 5.7](construct-binary-tree-from-preorder-and-inorder.md) to two dimensions.

**Top-down uniformity check.** Checking `isUniform` before recursing terminates immediately on homogeneous regions without allocating child nodes, using an early-exit scan with zero auxiliary allocation.

<div class="callout keyidea">
<span class="label">Key idea</span>

Address every subgrid in-place using `(row, col, size)` and run a short-circuiting uniformity check before subdividing. Uniform squares terminate as leaf nodes immediately, while heterogeneous squares split cleanly into four quadrants of side `size / 2` with no submatrix copying.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When `size == 1`, a $1 \times 1$ subgrid is trivially uniform and must return a leaf node (`isLeaf = true`) so `half = size / 2 = 0` is never recursed upon. For leaf nodes, `val` must reflect `grid[row][col] == 1` and all four child pointers must remain `null`; for internal nodes (`isLeaf = false`), the problem allows `val` to be either `true` or `false`.

</div>

**Intermediate state progression** on `grid = [[0, 1], [1, 0]]`:

| Step | Call `(row, col, size)` | Cells Inspected | Uniform? | Node Created |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `buildTree(0, 0, 2)` | `(0,0)=0, (0,1)=1` | No (early exit) | Internal (`isLeaf=false`), split `half=1` |
| 2 | `buildTree(0, 0, 1)` | `(0,0)=0` | Yes | `topLeft`: Leaf (`val=false, isLeaf=true`) |
| 3 | `buildTree(0, 1, 1)` | `(0,1)=1` | Yes | `topRight`: Leaf (`val=true, isLeaf=true`) |
| 4 | `buildTree(1, 0, 1)` | `(1,0)=1` | Yes | `bottomLeft`: Leaf (`val=true, isLeaf=true`) |
| 5 | `buildTree(1, 1, 1)` | `(1,1)=0` | Yes | `bottomRight`: Leaf (`val=false, isLeaf=true`) |

## Approach 1: Recursive Quadrant Split (Optimal)

```kotlin
class ConstructQuadTree {
    data class Node(
        var `val`: Boolean,
        var isLeaf: Boolean,
        var topLeft: Node? = null, var topRight: Node? = null,
        var bottomLeft: Node? = null, var bottomRight: Node? = null
    )

    /**
     * @param grid n x n grid (n a power of 2)
     * @return     quad-tree root
     */
    fun construct(grid: Array<IntArray>): Node? {
        return buildTree(grid, 0, 0, grid.size)
    }

    private fun isUniform(grid: Array<IntArray>, row: Int, col: Int, size: Int): Boolean {
        if (size == 0) return true

        val firstVal = grid[row][col]
        for (r in row until row + size) {
            for (c in col until col + size) {
                if (grid[r][c] != firstVal) return false
            }
        }
        return true
    }

    private fun buildTree(grid: Array<IntArray>, row: Int, col: Int, size: Int): Node {
        if (isUniform(grid, row, col, size)) {
            return Node(grid[row][col] == 1, true)
        }

        val half = size / 2
        return Node(
            true, false,
            buildTree(grid, row, col, half),
            buildTree(grid, row, col + half, half),
            buildTree(grid, row + half, col, half),
            buildTree(grid, row + half, col + half, half)
        )
    }
}
```

```java
public class ConstructQuadTree {
    static class Node {
        public boolean val, isLeaf;
        public Node topLeft, topRight, bottomLeft, bottomRight;

        public Node(boolean val, boolean isLeaf) { this.val = val; this.isLeaf = isLeaf; }

        public Node(boolean val, boolean isLeaf, Node tl, Node tr, Node bl, Node br) {
            this.val = val;
            this.isLeaf = isLeaf;
            this.topLeft = tl;
            this.topRight = tr;
            this.bottomLeft = bl;
            this.bottomRight = br;
        }
    }

    private boolean uniform(int[][] grid, int row, int col, int size) {
        int first = grid[row][col];

        for (int r = row; r < row + size; r++)
            for (int c = col; c < col + size; c++)
                if (grid[r][c] != first) return false;
        return true;
    }

    private Node build(int[][] grid, int row, int col, int size) {
        if (uniform(grid, row, col, size)) {
            return new Node(grid[row][col] == 1, true);
        }

        int h = size / 2;
        return new Node(true, false,
            build(grid, row, col, h),
            build(grid, row, col + h, h),
            build(grid, row + h, col, h),
            build(grid, row + h, col + h, h));
    }

    /**
     * @param grid n x n grid (n a power of 2)
     * @return     quad-tree root
     */
    public Node construct(int[][] grid) {
        return build(grid, 0, 0, grid.length);
    }
}
```

```cpp
class ConstructQuadTree {
    bool uniform(std::vector<std::vector<int>>& grid, int row, int col, int size) {
        int first = grid[row][col];

        for (int r = row; r < row + size; r++)
            for (int c = col; c < col + size; c++)
                if (grid[r][c] != first) return false;
        return true;
    }

    Node* build(std::vector<std::vector<int>>& grid, int row, int col, int size) {
        if (uniform(grid, row, col, size)) {
            return new Node(grid[row][col] == 1, true);
        }

        int h = size / 2;
        return new Node(true, false,
            build(grid, row, col, h),
            build(grid, row, col + h, h),
            build(grid, row + h, col, h),
            build(grid, row + h, col + h, h));
    }

public:
    /**
     * @param grid n x n grid (n a power of 2)
     * @return     quad-tree root
     */
    Node* construct(std::vector<std::vector<int>>& grid) {
        return build(grid, 0, 0, grid.size());
    }
};
```

```python
class Node:
    def __init__(self, val, is_leaf, tl=None, tr=None, bl=None, br=None):
        self.val = val
        self.is_leaf = is_leaf
        self.top_left, self.top_right = tl, tr
        self.bottom_left, self.bottom_right = bl, br

def construct(grid: list[list[int]]) -> "Node":
    """
    @param grid: n x n grid (n a power of 2)
    @return:     quad-tree root
    """
    def uniform(row, col, size):
        first = grid[row][col]
        return all(grid[r][c] == first
                   for r in range(row, row + size)
                   for c in range(col, col + size))

    def build(row, col, size):
        if uniform(row, col, size):
            return Node(grid[row][col] == 1, True)

        h = size // 2
        return Node(True, False,
                    build(row, col, h),
                    build(row, col + h, h),
                    build(row + h, col, h),
                    build(row + h, col + h, h))

    return build(0, 0, len(grid))
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct QuadNode {
    val: bool,
    is_leaf: bool,
    top_left: Option<NodeIndex>,
    top_right: Option<NodeIndex>,
    bottom_left: Option<NodeIndex>,
    bottom_right: Option<NodeIndex>,
}

struct QuadArena {
    nodes: Vec<QuadNode>,
}

impl QuadArena {
    pub fn construct(grid: &[Vec<i32>]) -> (Self, Option<NodeIndex>) {
        if grid.is_empty() {
            return (Self { nodes: Vec::new() }, None);
        }

        let mut arena = Self { nodes: Vec::new() };
        let root = arena.build(grid, 0, 0, grid.len());
        (arena, Some(root))
    }

    fn is_uniform(grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> bool {
        let first = grid[row][col];
        (row..row + size).all(|r| (col..col + size).all(|c| grid[r][c] == first))
    }

    fn build(&mut self, grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> NodeIndex {
        if Self::is_uniform(grid, row, col, size) {
            return self.push(QuadNode {
                val: grid[row][col] == 1,
                is_leaf: true,
                top_left: None,
                top_right: None,
                bottom_left: None,
                bottom_right: None,
            });
        }

        let h = size / 2;
        let top_left = Some(self.build(grid, row, col, h));
        let top_right = Some(self.build(grid, row, col + h, h));
        let bottom_left = Some(self.build(grid, row + h, col, h));
        let bottom_right = Some(self.build(grid, row + h, col + h, h));

        self.push(QuadNode {
            val: true,
            is_leaf: false,
            top_left,
            top_right,
            bottom_left,
            bottom_right,
        })
    }

    fn push(&mut self, node: QuadNode) -> NodeIndex {
        let id = self.nodes.len();
        self.nodes.push(node);
        id
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param grid n x n grid (n a power of 2)
    /// @return     quad-tree root
    pub fn construct(grid: Vec<Vec<i32>>) -> Option<Rc<RefCell<Node>>> {
        fn is_uniform(grid: &[Vec<i32>], row: usize, col: usize, size: usize) -> bool {
            let first = grid[row][col];
            (row..row + size).all(|r| (col..col + size).all(|c| grid[r][c] == first))
        }

        fn build(
            grid: &[Vec<i32>],
            row: usize,
            col: usize,
            size: usize,
        ) -> Option<Rc<RefCell<Node>>> {
            if is_uniform(grid, row, col, size) {
                return Some(Rc::new(RefCell::new(Node::new(
                    grid[row][col] == 1,
                    true,
                ))));
            }

            let h = size / 2;
            let node = Rc::new(RefCell::new(Node::new(true, false)));
            {
                let mut n = node.borrow_mut();
                n.top_left = build(grid, row, col, h);
                n.top_right = build(grid, row, col + h, h);
                n.bottom_left = build(grid, row + h, col, h);
                n.bottom_right = build(grid, row + h, col + h, h);
            }
            Some(node)
        }

        build(&grid, 0, 0, grid.len())
    }
}
```

## Dry Run

**Input:** `grid = [[0,1],[1,0]]` ($2 \times 2$, `half = 1`).

```
build(0,0,2): uniform? (0,0)=0, (0,1)=1 -> false. split:
  TL build(0,0,1): uniform (0) -> leaf 0.
  TR build(0,1,1): uniform (1) -> leaf 1.
  BL build(1,0,1): uniform (1) -> leaf 1.
  BR build(1,1,1): uniform (0) -> leaf 0.
root: val=true, isLeaf=false, quadrants [0,1,1,0]
```

## Complexity

**Time.** Let $n$ denote the side length of the $n \times n$ grid (which has $n^2$ cells and $\log_2 n$ halving levels). Scanning cells at each level yields $O(n^2 \log n)$ in the worst case with top-down uniformity checks (and $O(n^2)$ with a bottom-up merge or 2D prefix sums):

$$
T(n) = O(n^2 \log n) \quad (\text{or } O(n^2) \text{ bottom-up})
$$

Across each of the $\log_2 n$ recursion levels, the `isUniform` scans inspect at most all $n^2$ cells in aggregate; a bottom-up merge eliminates rescanning by combining four child leaf states in $O(1)$ time per internal node.

**Space.** The constructed quad-tree contains at most $O(n^2)$ nodes, and the recursion depth is $O(\log n)$:

$$
S(n) = O(n^2)
$$

A checkerboard grid forces subdivision down to every $1 \times 1$ cell, allocating $O(n^2)$ tree nodes while the call stack holds at most $O(\log n)$ active frames.

## Variants and Follow-Ups

- **The Skyline Problem** ([Section 7.8](../ch07-heaps/the-skyline-problem.md)): applies a related divide-and-conquer spatial decomposition.
- **Power-of-two precondition:** the four-way split divides `size` by $2$ at every level until reaching $1 \times 1$ cells. Any non-power-of-two dimension cannot be halved evenly into four congruent square quadrants; the problem guarantees $n = 2^k$, keeping the `(row, col, size)` arithmetic exact.
