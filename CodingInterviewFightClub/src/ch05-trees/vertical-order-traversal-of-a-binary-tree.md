# Vertical Order Traversal of a Binary Tree

> **Source:** [`src/main/kotlin/tree/VerticalOrderTraversalOfABinaryTree.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/VerticalOrderTraversalOfABinaryTree.kt)
> **Pattern:** coordinate-indexed BFS with column bucketing and min/max column bounds · **Core page**

## The Problem

Given the `root` of a binary tree, compute its **vertical order traversal**. Assign every node a pair of coordinates `(row, col)` where:

- The root sits at `(0, 0)`.
- For any node at `(r, c)`, its left child sits at `(r + 1, c - 1)` and its right child sits at `(r + 1, c + 1)`.

Group all nodes by column index `col` from leftmost (`minColumn`) to rightmost (`maxColumn`). Within each column, nodes are ordered from top to bottom (increasing `row`), breaking ties at the same `(row, col)` by ascending node value.

- Constraints: $0 \le n \le 1000$, where $n$ is the number of nodes; $0 \le \text{node.val} \le 1000$.

## Examples

```
Example 1:
Input:  root = [3, 9, 20, null, null, 15, 7]
Output: [[9], [3, 15], [20], [7]]
Explanation:
- Column -1: [9]       at (1, -1)
- Column  0: [3, 15]   at (0, 0) and (2, 0)
- Column  1: [20]      at (1, 1)
- Column  2: [7]       at (2, 2)

Example 2:
Input:  root = [1, 2, 3, 4, 5, 6, 7]
Output: [[4], [2], [1, 5, 6], [3], [7]]
Explanation:
- Nodes 5 and 6 both occupy coordinate (2, 0); tie-breaking by value places 5 before 6.
```

<figure>
<img src="../figures/ch05_vertical_order_traversal_of_a_binary_tree.svg" alt="Vertical Order Traversal of a Binary Tree diagram"/>
</figure>

## Intuition

Consider `root = [3, 9, 20, null, null, 15, 7]`. Imagine projecting every node straight down onto a horizontal number line: root `3` drops onto column `0`, its left child `9` drops onto `-1`, its right child `20` drops onto `+1`, `15` (left of `20`) lands back on `0`, and `7` (right of `20`) lands on `+2`. Tracking `minColumn = -1` and `maxColumn = +2` during traversal lets the final output iterate `col` contiguously from `-1` to `+2` without sorting the column keys at all.

**Why the baseline fails.** Collecting all `(col, row, val)` triples into a single flat array and sorting all $n$ triples globally takes $O(n \log n)$ time even when every column contains only a constant number of nodes. Bucketing by column with `minColumn..maxColumn` eliminates the cross-column sort factor and only sorts within columns (or within `(row, col)` cells).

**Formal coordinate invariant.** Define the coordinate map $\phi(u) = (r_u, c_u)$ inductively:

$$
\phi(\text{root}) = (0, 0), \qquad \phi(u.\text{left}) = (r_u + 1, c_u - 1), \qquad \phi(u.\text{right}) = (r_u + 1, c_u + 1)
$$

Because every edge changes $c$ by $\pm 1$, the set of occupied columns forms a contiguous integer interval $[c_{\min}, c_{\max}]$. Iterating $c$ from $c_{\min}$ to $c_{\max}$ visits every non-empty column in strictly ascending horizontal order in $O(c_{\max} - c_{\min} + 1) = O(n)$ time. Within each column $c$, sorting entries by the lexicographic key `(row, val)` produces the exact top-to-bottom, value-tie-broken ordering.

<div class="callout keyidea">
<span class="label">Key idea</span>

Track `minColumn` and `maxColumn` during BFS while bucketing nodes into a hash map keyed by `column`. Because column indices form a contiguous range `[minColumn, maxColumn]`, the outer column order requires zero sorting; only nodes inside each column (or same `(row, col)` cell) need ordering.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Two subtle edge cases arise in vertical order implementations. First, storing a column's values in a `TreeSet<Int>` (as in the simplified Kotlin source below) sorts by value across *all* rows in that column and deduplicates equal values; for strict LeetCode 987 semantics where two nodes at different rows must stay ordered by `row` first and duplicate values must be preserved, store `(row, val)` pairs per column and sort by `(row, val)`. Second, a DFS traversal does not visit rows in top-to-bottom order, so row indices must always be recorded explicitly when using DFS.

</div>

**Step-by-step state progression** on `root = [3, 9, 20, null, null, 15, 7]`:

| Step | Popped `(val, row, col)` | `minColumn` | `maxColumn` | Column Table Snapshot |
| ---: | :--- | ---: | ---: | :--- |
| 1 | `(3, 0, 0)` | `0` | `0` | `{0: [(0, 3)]}` |
| 2 | `(9, 1, -1)` | `-1` | `0` | `{-1: [(1, 9)], 0: [(0, 3)]}` |
| 3 | `(20, 1, 1)` | `-1` | `1` | `{-1: [(1, 9)], 0: [(0, 3)], 1: [(1, 20)]}` |
| 4 | `(15, 2, 0)` | `-1` | `1` | `{-1: [(1, 9)], 0: [(0, 3), (2, 15)], 1: [(1, 20)]}` |
| 5 | `(7, 2, 2)` | `-1` | `2` | `{-1: [(1, 9)], 0: [(0, 3), (2, 15)], 1: [(1, 20)], 2: [(2, 7)]}` |

## Approach 1: Global Triple Sort

Collect `(col, row, val)` for all $n$ nodes via DFS or BFS, sort the entire list lexicographically in $O(n \log n)$ time, and partition consecutive entries with equal `col`. This is concise, but sorts across all columns even when column counts are small.

## Approach 2: Column-Bucketed BFS with Min/Max Bounds (Optimal)

```kotlin
import java.util.*

class VerticalOrderTraversalOfABinaryTree {
    data class VerticalIndex(val node: TreeNode, val verticalIndex: Int)

    fun verticalTraversal(root: TreeNode?): List<List<Int>> {
        if (root == null) return emptyList()

        val columnTable = mutableMapOf<Int, TreeSet<Int>>()
        var minColumn = 0
        var maxColumn = 0

        val queue: Queue<VerticalIndex> = LinkedList()
        queue.offer(VerticalIndex(root, 0))

        while (queue.isNotEmpty()) {
            val (node, column) = queue.poll()

            columnTable.getOrPut(column) { TreeSet() }.add(node.`val`)

            // Update min and max column indices
            minColumn = minOf(minColumn, column)
            maxColumn = maxOf(maxColumn, column)

            node.left?.let { queue.offer(VerticalIndex(it, column - 1)) }
            node.right?.let { queue.offer(VerticalIndex(it, column + 1)) }
        }

        val result = mutableListOf<List<Int>>()
        for (col in minColumn..maxColumn) {
            result.add(columnTable[col]!!.toList())
        }

        return result
    }
}
```

```java
import java.util.*;

public class VerticalOrderTraversalOfABinaryTree {
    private record Entry(TreeNode node, int row, int col) {}

    public List<List<Integer>> verticalTraversal(TreeNode root) {
        List<List<Integer>> result = new ArrayList<>();
        if (root == null) return result;

        Map<Integer, List<int[]>> columnTable = new HashMap<>();
        int minCol = 0;
        int maxCol = 0;

        Deque<Entry> queue = new ArrayDeque<>();
        queue.offer(new Entry(root, 0, 0));

        while (!queue.isEmpty()) {
            Entry cur = queue.poll();
            columnTable
                .computeIfAbsent(cur.col(), k -> new ArrayList<>())
                .add(new int[]{cur.row(), cur.node().val});

            minCol = Math.min(minCol, cur.col());
            maxCol = Math.max(maxCol, cur.col());

            if (cur.node().left != null) {
                queue.offer(new Entry(cur.node().left, cur.row() + 1, cur.col() - 1));
            }
            if (cur.node().right != null) {
                queue.offer(new Entry(cur.node().right, cur.row() + 1, cur.col() + 1));
            }
        }

        for (int col = minCol; col <= maxCol; col++) {
            List<int[]> items = columnTable.get(col);
            items.sort((a, b) -> a[0] != b[0] ? Integer.compare(a[0], b[0]) : Integer.compare(a[1], b[1]));
            List<Integer> columnValues = new ArrayList<>(items.size());

            for (int[] item : items) {
                columnValues.add(item[1]);
            }
            result.add(columnValues);
        }

        return result;
    }
}
```

```cpp
#include <algorithm>
#include <queue>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>

class VerticalOrderTraversalOfABinaryTree {
public:
    std::vector<std::vector<int>> verticalTraversal(TreeNode* root) {
        std::vector<std::vector<int>> result;
        if (root == nullptr) return result;

        std::unordered_map<int, std::vector<std::pair<int, int>>> columnTable;
        int minCol = 0;
        int maxCol = 0;

        std::queue<std::tuple<TreeNode*, int, int>> q;
        q.push({root, 0, 0});

        while (!q.empty()) {
            auto [node, row, col] = q.front();
            q.pop();

            columnTable[col].push_back({row, node->val});
            minCol = std::min(minCol, col);
            maxCol = std::max(maxCol, col);

            if (node->left != nullptr) q.push({node->left, row + 1, col - 1});
            if (node->right != nullptr) q.push({node->right, row + 1, col + 1});
        }

        result.reserve(maxCol - minCol + 1);

        for (int col = minCol; col <= maxCol; col++) {
            auto& items = columnTable[col];
            std::sort(items.begin(), items.end());
            std::vector<int> columnValues;
            columnValues.reserve(items.size());

            for (const auto& [row, val] : items) {
                columnValues.push_back(val);
            }
            result.push_back(std::move(columnValues));
        }

        return result;
    }
};
```

```python
from collections import defaultdict, deque
from typing import Optional

def vertical_traversal(root: Optional["TreeNode"]) -> list[list[int]]:
    if root is None:
        return []

    column_table: dict[int, list[tuple[int, int]]] = defaultdict(list)
    min_col = 0
    max_col = 0

    queue = deque([(root, 0, 0)])

    while queue:
        node, row, col = queue.popleft()
        column_table[col].append((row, node.val))
        min_col = min(min_col, col)
        max_col = max(max_col, col)

        if node.left is not None:
            queue.append((node.left, row + 1, col - 1))
        if node.right is not None:
            queue.append((node.right, row + 1, col + 1))

    result: list[list[int]] = []

    for col in range(min_col, max_col + 1):
        column_table[col].sort()
        result.append([val for _, val in column_table[col]])

    return result
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::collections::{HashMap, VecDeque};

type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn vertical_traversal(&self, root: Option<NodeIndex>) -> Vec<Vec<i32>> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut columns: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();
        let mut queue = VecDeque::from([(root_idx, 0_i32, 0_i32)]);
        let mut min_col = 0;
        let mut max_col = 0;

        while let Some((idx, row, col)) = queue.pop_front() {
            let node = &self.nodes[idx];
            columns.entry(col).or_default().push((row, node.val));
            min_col = min_col.min(col);
            max_col = max_col.max(col);

            if let Some(left) = node.left {
                queue.push_back((left, row + 1, col - 1));
            }
            if let Some(right) = node.right {
                queue.push_back((right, row + 1, col + 1));
            }
        }

        let mut result = Vec::with_capacity((max_col - min_col + 1) as usize);

        for col in min_col..=max_col {
            if let Some(mut items) = columns.remove(&col) {
                items.sort_unstable();
                result.push(items.into_iter().map(|(_, val)| val).collect());
            }
        }

        result
    }
}
```

```rust
// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::{HashMap, VecDeque};
use std::rc::Rc;

impl Solution {
    pub fn vertical_traversal(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let mut columns: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();
        let mut queue = VecDeque::from([(root_rc, 0_i32, 0_i32)]);
        let mut min_col = 0;
        let mut max_col = 0;

        while let Some((node_rc, row, col)) = queue.pop_front() {
            let (val, left_child, right_child) = {
                let borrowed = node_rc.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            columns.entry(col).or_default().push((row, val));
            min_col = min_col.min(col);
            max_col = max_col.max(col);

            if let Some(left) = left_child {
                queue.push_back((left, row + 1, col - 1));
            }
            if let Some(right) = right_child {
                queue.push_back((right, row + 1, col + 1));
            }
        }

        let mut result = Vec::with_capacity((max_col - min_col + 1) as usize);

        for col in min_col..=max_col {
            if let Some(mut items) = columns.remove(&col) {
                items.sort_unstable();
                result.push(items.into_iter().map(|(_, val)| val).collect());
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `root = [1, 2, 3, 4, 5, 6, 7]`

```
BFS queue expansion:
  pop (1, r=0, c=0)  -> col[0]  = [(0,1)],        min=0,  max=0
  pop (2, r=1, c=-1) -> col[-1] = [(1,2)],        min=-1, max=0
  pop (3, r=1, c=1)  -> col[1]  = [(1,3)],        min=-1, max=1
  pop (4, r=2, c=-2) -> col[-2] = [(2,4)],        min=-2, max=1
  pop (5, r=2, c=0)  -> col[0]  = [(0,1),(2,5)],  min=-2, max=1
  pop (6, r=2, c=0)  -> col[0]  = [(0,1),(2,5),(2,6)]
  pop (7, r=2, c=2)  -> col[2]  = [(2,7)],        min=-2, max=2

Emit columns -2..=2 (sorted by (row, val)):
  col -2: [4]
  col -1: [2]
  col  0: [1, 5, 6]
  col  1: [3]
  col  2: [7]

Return [[4], [2], [1, 5, 6], [3], [7]]
```

## Complexity

**Time.** Let $n$ denote the number of nodes, $W$ the number of distinct columns, and $n_c$ the number of nodes in column $c$ ($\sum_c n_c = n$). BFS takes $O(n)$ time and sorting each column takes $\sum_{c} O(n_c \log n_c)$:

$$
T(n) = O\!\left(n + \sum_{c} n_c \log n_c\right) \le O\!\left(n \log \frac{n}{W}\right) \le O(n \log n)
$$

When nodes are spread across $W = \Theta(n)$ columns, per-column sorting approaches $O(n)$.

**Space.** The column map and BFS queue together store at most $n$ node entries:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Binary Tree Vertical Order Traversal (Left-to-Right Tie-Breaking):** when same-`(row, col)` ties are broken by left-to-right tree position rather than node value, BFS visits every cell in exact left-to-right order, removing all sorting and reducing total time strictly to $O(n)$.
- **Top View / Bottom View of a Binary Tree:** keep only the first (top view) or last (bottom view) node seen per column during BFS, requiring $O(n)$ time and $O(W)$ column storage.
- **Diagonal Traversal:** assign `diag = row - col` (or keep `diag` unchanged on right children and increment on left children) to group nodes along $45^\circ$ diagonals.
