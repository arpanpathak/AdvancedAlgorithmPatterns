# 17.15 Longest Path With Different Adjacent Characters

> **Source**: [`src/main/kotlin/tree/LongestPathWithDifferentAdjacentCharacters.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/LongestPathWithDifferentAdjacentCharacters.kt)
> **Pattern**: tree DP with a character constraint · **Core page**

## The Problem

Given a tree of `n` vertices labeled `0` through `n - 1` rooted at vertex `0` (represented by a `parent` array where `parent[0] = -1` and `parent[i]` is the parent of vertex `i` for $i \ge 1$) and a string `s` of length `n` assigning character `s[i]` to vertex `i`, return the length (in number of vertices) of the longest simple path in which **no two adjacent vertices share the same character**. The path may start and end at any vertices; a single vertex forms a valid path of length `1`.

- Constraints: $1 \le n \le 10^5$; `s` consists of lowercase English letters.

## Examples

```
Input:  parent = [-1,0,0,1,1,2], s = "abacbe"
Output: 3
Explanation: Vertex labels are 0:'a', 1:'b', 2:'a', 3:'c', 4:'b', 5:'e'. Edges
             0('a')-2('a') and 1('b')-4('b') connect equal characters and cannot be
             used. The remaining valid edges form components {0-1-3} and {2-5}, so the
             longest valid path is 0 -> 1 -> 3 ('a' -> 'b' -> 'c') with 3 vertices.

Input:  parent = [-1,0,0,0], s = "aabc"
Output: 3
Explanation: Vertex 0 ('a') connects to children 1 ('a'), 2 ('b'), and 3 ('c'). Edge
             0-1 is blocked because both endpoints have label 'a', while 0-2 and 0-3
             are valid. Joining the two valid child chains through root 0 yields the
             path 2 -> 0 -> 3 ('b' -> 'a' -> 'c') of length 3.
```

<figure>
<img src="../figures/ch17_longest_path_with_different_adjacent_characters.svg" alt="Longest Path With Different Adjacent Characters diagram"/>
</figure>

## Intuition: Post-Order Tree DP with an Adjacent-Character Filter

Walk bottom-up through the example tree `parent = [-1, 0, 0, 1, 1, 2]` with labels `s = "abacbe"`. At vertex `1` (`'b'`), its two leaf children are `3` (`'c'`, chain length `1`) and `4` (`'b'`, chain length `1`): vertex `3` differs from `'b'` so it extends `1` to a downward chain of length `2` (`1 -> 3`), whereas vertex `4` matches `'b'` and cannot attach. At root `0` (`'a'`), child `1` (`'b'`, chain length `2`) attaches to form the 3-vertex path `0 -> 1 -> 3` (`'a'-'b'-'c'`), while child `2` (`'a'`) is blocked from attaching to `0` even though `2`'s own subtree (`2 -> 5`, `'a'-'e'`) was still measured internally.

### Why the Baseline Fails

Running BFS or DFS from each of the $n$ vertices to find the longest valid alternating-character path costs $\Theta(n^2)$ time, which times out for $n = 10^5$. Because the graph is a tree, every simple path has a unique highest vertex (lowest common ancestor), so recomputing overlapping subpaths from every start vertex is redundant.

### The Structural Invariant

This problem inverts the post-order chain dynamic program from [Section 5.21](../ch05-trees/longest-univalue-path.md): a child's downward valid chain can connect to `node` if and only if **`s[child] != s[node]`**. Each `dfs(node)` call returns the length (in vertices) of the longest valid downward chain starting at `node`, while updating the global diameter `maxLength` by combining the best two valid child branches meeting at `node` (mirroring [Section 5.4](../ch05-trees/binary-tree-maximum-path-sum.md)). Physically in the loop over `children[node]`, `dfs(child)` always executes first so internal paths inside `child`'s subtree still update `maxLength`, and only when `s[child] != s[node]` does the algorithm splice `maxDepth + childDepth` into `maxLength` and raise `maxDepth` to `max(maxDepth, childDepth + 1)`:

```kotlin
fun dfs(node: Int): Int {
    var maxDepth = 1

    for (child in children[node]) {
        val childDepth = dfs(child)

        if (s[child] != s[node]) {          // adjacent chars must differ
            // candidate through this node: maxDepth-so-far + childDepth
            maxLength = maxOf(maxLength, maxDepth + childDepth)
            maxDepth = maxOf(maxDepth, childDepth + 1)
        }
    }
    return maxDepth
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Evaluating `maxLength = maxOf(maxLength, maxDepth + childDepth)` *before* updating `maxDepth = maxOf(maxDepth, childDepth + 1)` automatically combines the longest valid branch seen so far with the current valid child branch without needing two separate `top1` and `top2` variables.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always invoke `dfs(child)` *unconditionally* before checking `s[child] != s[node]`. Skipping the recursive call when characters match would fail to discover longer valid paths contained entirely inside `child`'s subtree.

</div>

### Intermediate State Progression (`parent = [-1, 0, 0, 1, 1, 2]`, `s = "abacbe"`)

| Post-Order `node` (`s[node]`) | Valid Children (`s[child] != s[node]`) | Candidate `maxDepth + childDepth` | Returned `maxDepth` | Global `maxLength` |
|-------------------------------|----------------------------------------|-----------------------------------|---------------------|--------------------|
| `3` (`'c'`) | none (leaf) | - | `1` | `1` |
| `4` (`'b'`) | none (leaf) | - | `1` | `1` |
| `1` (`'b'`) | `3` (`'c'`, depth `1`); `4` (`'b'`, skipped) | `1 + 1 = 2` | `2` | `2` |
| `5` (`'e'`) | none (leaf) | - | `1` | `2` |
| `2` (`'a'`) | `5` (`'e'`, depth `1`) | `1 + 1 = 2` | `2` | `2` |
| `0` (`'a'`) | `1` (`'b'`, depth `2`); `2` (`'a'`, skipped) | `1 + 2 = 3` (`3-1-0`) | `3` | `3` |

## Approach 1: BFS from Every Vertex ($O(n^2)$)

Treating the tree as an undirected graph and running BFS from each vertex finds the longest valid path in $O(n^2)$ time, which exceeds time limits for $n = 10^5$.

## Approach 2: Post-Order Chain Dynamic Programming (Optimal)

```kotlin
class LongestPathWithDifferentAdjacentCharacters {
    /**
     * @param parent parent array (-1 = root)
     * @param s      node characters
     * @return       longest path with differing adjacent chars
     */
    fun longestPath(parent: IntArray, s: String): Int {
        val children = Array(parent.size) { mutableListOf<Int>() }
        for (i in 1 until parent.size) {
            children[parent[i]].add(i)
        }

        var maxLength = 1

        fun dfs(node: Int): Int {
            var maxDepth = 1

            for (child in children[node]) {
                val childDepth = dfs(child)

                if (s[child] != s[node]) {
                    maxLength = maxOf(maxLength, maxDepth + childDepth)
                    maxDepth = maxOf(maxDepth, childDepth + 1)
                }
            }
            return maxDepth
        }

        dfs(0)
        return maxLength
    }
}
```

```java
import java.util.*;

public class LongestPathWithDifferentAdjacentCharacters {
    private List<Integer>[] children;
    private String s;
    private int best = 1;

    private int dfs(int node) {
        int maxDepth = 1;

        for (int child : children[node]) {
            int childDepth = dfs(child);

            if (s.charAt(child) != s.charAt(node)) {
                best = Math.max(best, maxDepth + childDepth);
                maxDepth = Math.max(maxDepth, childDepth + 1);
            }
        }

        return maxDepth;
    }

    /**
     * @param parent parent array (-1 = root)
     * @param s      node characters
     * @return       longest path with differing adjacent chars
     */
    public int longestPath(int[] parent, String s) {
        this.s = s;
        int n = parent.length;
        children = new ArrayList[n];

        for (int i = 0; i < n; i++) children[i] = new ArrayList<>();

        for (int i = 1; i < n; i++) children[parent[i]].add(i);

        dfs(0);
        return best;
    }
}
```

```cpp
#include <vector>
#include <string>
#include <algorithm>

class LongestPathWithDifferentAdjacentCharacters {
    std::vector<std::vector<int>> children;
    std::string s;
    int best = 1;

    int dfs(int node) {
        int maxDepth = 1;

        for (int child : children[node]) {
            int childDepth = dfs(child);

            if (s[child] != s[node]) {
                best = std::max(best, maxDepth + childDepth);
                maxDepth = std::max(maxDepth, childDepth + 1);
            }
        }

        return maxDepth;
    }

public:
    /**
     * @param parent parent array (-1 = root)
     * @param s      node characters
     * @return       longest path with differing adjacent chars
     */
    int longestPath(std::vector<int>& parent, std::string s) {
        this->s = s;
        children.assign(parent.size(), {});

        for (int i = 1; i < (int)parent.size(); i++) children[parent[i]].push_back(i);

        dfs(0);
        return best;
    }
};
```

```python
def longest_path(parent: list[int], s: str) -> int:
    """
    @param parent: parent array (-1 = root)
    @param s:      node characters
    @return:       longest path with differing adjacent chars
    """
    children = [[] for _ in range(len(parent))]

    for i in range(1, len(parent)):
        children[parent[i]].append(i)

    best = 1

    def dfs(node: int) -> int:
        nonlocal best
        max_depth = 1

        for child in children[node]:
            child_depth = dfs(child)

            if s[child] != s[node]:
                best = max(best, max_depth + child_depth)
                max_depth = max(max_depth, child_depth + 1)

        return max_depth

    dfs(0)
    return best
```

```rust
impl Solution {
    /// @param parent parent array (-1 = root)
    /// @param s      node characters
    /// @return       longest path with differing adjacent chars
    pub fn longest_path(parent: Vec<i32>, s: String) -> i32 {
        let n = parent.len();
        let mut children = vec![Vec::new(); n];

        for i in 1..n { children[parent[i] as usize].push(i); }

        let bytes: Vec<char> = s.chars().collect();
        let mut best = 1;

        fn dfs(node: usize, children: &Vec<Vec<usize>>, s: &Vec<char>, best: &mut i32) -> i32 {
            let mut max_depth = 1;

            for &child in &children[node] {
                let child_depth = dfs(child, children, s, best);

                if s[child] != s[node] {
                    *best = (*best).max(max_depth + child_depth);
                    max_depth = max_depth.max(child_depth + 1);
                }
            }

            max_depth
        }

        dfs(0, &children, &bytes, &mut best);
        best
    }
}
```

## Dry Run

**Input:** `parent = [-1,0,0,1,1,2], s = "abacbe"`.

```
children: 0:[1,2], 1:[3,4], 2:[5]
dfs(3): leaf -> 1.  dfs(4): leaf -> 1.
dfs(1): child 3 'c' != 'b' -> best = max(1, 1+1) = 2.  maxDepth = 2.
        child 4 'e' != 'b' -> best = max(2, 2+1) = 3.  maxDepth = 2.
dfs(5): leaf -> 1.
dfs(2): child 5 'e' != 'a' -> best = max(3, 1+1) = 3.  maxDepth = 2.
dfs(0): child 1 'b' != 'a' -> best = max(3, 1+2) = 3.  maxDepth = 3.
        child 2 'a' == 'a' -> edge blocked, branch skipped.
Output: best = 3 ✓
```

Because vertex 0 and its child vertex 2 both carry the character `'a'`, the edge `(0, 2)` cannot participate in any valid path. Vertex 2's subtree is still evaluated internally during its own recursive call, while the character guard prevents extending that chain upward through vertex 0. The optimal path is the 3-vertex path `3 -> 1 -> 4` (`c-b-e`) or `0 -> 1 -> 3` (`a-b-c`).

## Complexity

**Time.** Single post-order traversal:

$$
T(n) = O(n)
$$

**Space.** Children adjacency lists and recursion stack:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Binary Tree Maximum Path Sum** ([5.4](../ch05-trees/binary-tree-maximum-path-sum.md)): Uses the same pattern separating global path maximums from upward-returned single chains.
- **Longest Univalue Path** ([5.21](../ch05-trees/longest-univalue-path.md)): Enforces equal adjacent labels rather than distinct adjacent labels.
- **Follow-up question:** *Why does the character guard still allow valid paths strictly inside a skipped child's subtree?* Because `dfs(child)` executes unconditionally before the character comparison, all paths wholly contained within `child`'s subtree update `maxLength`. The guard only prevents connecting `child` to `node` across an invalid edge.
