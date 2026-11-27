# 9.37 Nested List Weighted Sum

> **Source:** [`src/main/kotlin/array/dfs/NestedListWeightedSum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/dfs/NestedListWeightedSum.kt)
> **Pattern:** depth-weighted recursion · **Core page**

## The Problem

Given a nested list of integers `nestedList`, where each element is a `NestedInteger` holding either a single integer or a list of `NestedInteger` elements, return the sum of every integer multiplied by its **nesting depth**. Top-level elements in `nestedList` have depth `1`, and each enclosing list increases the depth of its direct children by `1`. Empty nested lists contribute `0`, and integers may be negative, zero, or positive.

- Constraints: $1 \le |\text{nestedList}| \le 50$; integer values in $[-100, 100]$; maximum nesting depth $\le 50$.

## Examples

```
Input:  nestedList = [[1, 1], 2, [1, 1]]
Output: 10
Explanation: Four 1s lie at depth 2 and one 2 lies at depth 1:
             - First [1, 1] at depth 2:  1*2 + 1*2 = 4
             - Standalone 2 at depth 1:  2*1       = 2
             - Second [1, 1] at depth 2: 1*2 + 1*2 = 4
             Total weighted sum = 4 + 2 + 4 = 10.
```

```
Input:  nestedList = [1, [4, [6]]]
Output: 27
Explanation: Each integer is multiplied by its nesting depth:
             - 1 at depth 1: 1 * 1 = 1
             - 4 at depth 2: 4 * 2 = 8
             - 6 at depth 3: 6 * 3 = 18
             Total weighted sum = 1 + 8 + 18 = 27.
```

<figure>
<img src="../figures/ch09_nested_list_weighted_sum.svg" alt="Nested List Weighted Sum diagram"/>
</figure>

## Intuition: Depth-First Search Carrying the Current Depth

Picture opening nested boxes for `nestedList = [[1, 1], 2, [1, 1]]`. The outer list sits at depth `1`, so the standalone integer `2` contributes `2 * 1 = 2`. Stepping inside either inner list `[1, 1]` increases the depth to `2`, so each `1` contributes `1 * 2 = 2`; summing all five leaves yields `2 + 2 + 2 + 2 + 2 = 10`.

### Why Flattening First Is Inefficient

Let $n$ be the total number of integers and nested lists inside `nestedList`. A flattening baseline that first expands `nestedList` into a one-dimensional array of integers discards the nesting depth of every element, making it impossible to apply the required weights afterward. Preserving depths by materializing an intermediate list of `(value, depth)` pairs before summing works in $O(n)$ time, but incurs unnecessary $O(n)$ heap allocation even though each integer contributes independently to a single scalar sum.

### Recursive Forest Invariant

A `NestedInteger` collection represents a rooted forest in which every integer is a leaf at depth $d \ge 1$ and every nested list is an internal node whose children lie at depth $d + 1$. Let $L$ be the current list of `NestedInteger` elements, let $e \in L$ denote an individual element, and let $W(L, d)$ be the depth-weighted sum of all integers inside $L$. Because weighted summation distributes linearly across disjoint subtrees, $W(L, d)$ obeys the structural recurrence:

$$
W(L, d) = \sum_{e \in L}
\begin{cases}
e \cdot d & \text{if } e \text{ is an integer}, \\\\
W(e, d + 1) & \text{if } e \text{ is a nested list}.
\end{cases}
$$

In the recursive implementation `dfs(nested, depth)`, each integer leaf adds `element.getInteger() * depth` directly to the local `sum`, while each nested list triggers a child call `dfs(element.getList(), depth + 1)` and adds the returned subtotal. Passing `depth` downward as a function parameter maintains the exact level invariant for every active stack frame without mutating the input or allocating intermediate containers.

<div class="callout keyidea">
<span class="label">Key idea</span>

Treating `nestedList` as an implicit tree lets a single depth-first traversal with a `depth` parameter evaluate $W(\text{nestedList}, 1)$ in $O(n)$ time and $O(d)$ call-stack space, where $d$ is the maximum nesting depth.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Empty nested lists such as `[[[]]]` or `[1, [], [2]]` are valid inputs; the loop over an empty sublist performs zero iterations and returns `0` without special-case guards. Negative integers are also valid leaves and multiply directly by `depth`. If an input could exceed typical call-stack limits (larger than the $d \le 50$ constraint here), an iterative stack or breadth-first queue storing `(element, depth)` pairs avoids stack overflow.

</div>

### Step-by-Step State Progression

Tracing `nestedList = [[1, 1], 2, [1, 1]]` from `dfs(nestedList, 1)`:

| Step | Active Call Frame | Current Element | Depth | Leaf Contribution | Cumulative Sum |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `dfs([[1, 1], 2, [1, 1]], 1)` | `[1, 1]` (list) | `1` | descend to depth `2` | `0` |
| 2 | `dfs([1, 1], 2)` | `1` (int) | `2` | `1 * 2 = 2` | `2` |
| 3 | `dfs([1, 1], 2)` | `1` (int) | `2` | `1 * 2 = 2` | `4` |
| 4 | `dfs([[1, 1], 2, [1, 1]], 1)` | `2` (int) | `1` | `2 * 1 = 2` | `6` |
| 5 | `dfs([[1, 1], 2, [1, 1]], 1)` | `[1, 1]` (list) | `1` | descend to depth `2` | `6` |
| 6 | `dfs([1, 1], 2)` | `1` (int) | `2` | `1 * 2 = 2` | `8` |
| 7 | `dfs([1, 1], 2)` | `1` (int) | `2` | `1 * 2 = 2` | `10` |

```kotlin
fun dfs(nested: List<NestedInteger>, depth: Int): Int {
    var sum = 0

    for (element in nested) {
        if (element.isInteger()) {
            sum += element.getInteger() * depth
        } else {
            sum += dfs(element.getList(), depth + 1)
        }
    }
    return sum
}
return dfs(nestedList, 1)
```

## Approach 1: Depth-First Search (Optimal)

```kotlin
class NestedListWeightedSum {
    /**
     * @param nestedList nested integers
     * @return           depth-weighted sum
     */
    fun depthSum(nestedList: List<NestedInteger>): Int {
        fun dfs(nested: List<NestedInteger>, depth: Int): Int {
            var sum = 0

            for (element in nested) {
                if (element.isInteger()) {
                    sum += element.getInteger() * depth
                } else {
                    sum += dfs(element.getList(), depth + 1)
                }
            }
            return sum
        }

        return dfs(nestedList, 1)
    }
}
```

```java
public class NestedListWeightedSum {
    private int dfs(List<NestedInteger> list, int depth) {
        int sum = 0;

        for (NestedInteger element : list) {
            sum += element.isInteger()
                ? element.getInteger() * depth
                : dfs(element.getList(), depth + 1);
        }

        return sum;
    }

    /**
     * @param nestedList nested integers
     * @return           depth-weighted sum
     */
    public int depthSum(List<NestedInteger> nestedList) {
        return dfs(nestedList, 1);
    }
}
```

```cpp
#include <vector>

class NestedListWeightedSum {
    int dfs(std::vector<NestedInteger>& list, int depth) {
        int sum = 0;

        for (auto& element : list) {
            sum += element.isInteger()
                ? element.getInteger() * depth
                : dfs(element.getList(), depth + 1);
        }

        return sum;
    }

public:
    /**
     * @param nestedList nested integers
     * @return           depth-weighted sum
     */
    int depthSum(std::vector<NestedInteger>& nestedList) {
        return dfs(nestedList, 1);
    }
};
```

```python
def depth_sum(nested_list: list) -> int:
    """
    @param nested_list: nested integers
    @return:            depth-weighted sum
    """

    def dfs(nested: list, depth: int) -> int:
        total = 0

        for element in nested:
            if element.isInteger():
                total += element.getInteger() * depth
            else:
                total += dfs(element.getList(), depth + 1)

        return total

    return dfs(nested_list, 1)
```

```rust
impl Solution {
    /// @param nested_list nested integers
    /// @return            depth-weighted sum
    pub fn depth_sum(nested_list: Vec<NestedInteger>) -> i32 {
        fn dfs(nested: &[NestedInteger], depth: i32) -> i32 {
            nested
                .iter()
                .map(|e| {
                    if e.is_integer() {
                        e.get_integer() * depth
                    } else {
                        dfs(&e.get_list(), depth + 1)
                    }
                })
                .sum()
        }
        dfs(&nested_list, 1)
    }
}
```

## Dry Run

**Input:** `nestedList = [[1, 1], 2, [1, 1]]`.

```
call                        | element | depth | contribution | running sum
----------------------------+---------+-------+--------------+------------
dfs([[1,1], 2, [1,1]], 1)   | [1, 1]  |   1   | recurse(d=2) |  0
  dfs([1, 1], 2)            | 1       |   2   | 1 * 2 = 2    |  2
  dfs([1, 1], 2)            | 1       |   2   | 1 * 2 = 2    |  4 (returns 4)
dfs([[1,1], 2, [1,1]], 1)   | 2       |   1   | 2 * 1 = 2    |  6
dfs([[1,1], 2, [1,1]], 1)   | [1, 1]  |   1   | recurse(d=2) |  6
  dfs([1, 1], 2)            | 1       |   2   | 1 * 2 = 2    |  8
  dfs([1, 1], 2)            | 1       |   2   | 1 * 2 = 2    | 10 (returns 4)

Output: 10 ✓
```

## Complexity

Let $n$ be the total number of integers and nested lists in `nestedList`, and let $d$ be the maximum nesting depth.

**Time.** Each integer leaf and nested list node is visited once:

$$
T(n) = O(n)
$$

**Space.** Call-stack frames active simultaneously along the deepest root-to-leaf path:

$$
S(n) = O(d)
$$

## Variants and Follow-Ups

- **Flatten Nested List Iterator** ([18.5](../ch18-design-caches/flatten-nested-list-iterator.md)): an iterative stack-based traversal over the same `NestedInteger` structure.
- **Interview follow-up:** "How does the inverse depth-weighted sum work?" Each integer is weighted by `maxDepth - depth + 1`. This can be computed either in two passes (computing `maxDepth` first, then accumulating weighted values) or in a single breadth-first pass that adds the running unweighted sum to the total at every level.
