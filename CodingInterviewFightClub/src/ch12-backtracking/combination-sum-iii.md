# 12.13 Combination Sum III

> **Source:** [`src/main/kotlin/array/backtracking/CombinationSum3.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/backtracking/CombinationSum3.kt)
> **Pattern:** k-size + fixed-sum backtracking · **Core page**

## The Problem

Given two integers `k` and `n`, find all valid combinations of exactly `k` distinct digits chosen from `{1, 2, 3, 4, 5, 6, 7, 8, 9}` whose elements sum to `n`. Each digit may be used at most once in a given combination. Element order does not distinguish combinations (`[1, 2, 4]` and `[4, 2, 1]` are the same combination), and the returned list must contain no duplicates. If no valid combination exists, return an empty list `[]`.

- Constraints: $1 \le k \le 9$; $1 \le n \le 60$.

## Examples

```
Input:  k = 3, n = 7
Output: [[1, 2, 4]]
Explanation: Among all 3-element subsets of {1..9}, only 1 + 2 + 4 = 7 sums to 7.
             The smallest triple without 1 is 2 + 3 + 4 = 9 > 7, so no other valid
             combination exists.
```

```
Input:  k = 3, n = 9
Output: [[1, 2, 6], [1, 3, 5], [2, 3, 4]]
Explanation: Three distinct triples from {1..9} sum to 9: 1 + 2 + 6 = 9, 1 + 3 + 5 = 9,
             and 2 + 3 + 4 = 9. Any triple starting at 3 or higher sums to at least
             3 + 4 + 5 = 12 > 9.
```

<figure>
<img src="../figures/ch12_combination_sum_iii.svg" alt="Combination Sum III diagram"/>
</figure>

## Intuition: Combinations with a Sum Constraint

Trace `k = 3, n = 7` starting from digit `1`. Choosing `1` and `2` leaves `remaining = 4` and one slot to fill from `3..9`. Trying `3` leaves `remaining = 1` with next candidates starting at `4`: because `1 - 4 < 0`, `4` already overshoots, and every larger digit `5..9` overshoots by even more, so the loop exits immediately via `break`. Backtracking to `[1, 2]` tries `4`, hitting both `curr.size == 3` and `remaining == 0` to record `[1, 2, 4]`, and the next candidate `5` immediately triggers `4 - 5 < 0` and breaks out of `5..9`.

Generating all $\binom{9}{k}$ subsets of `{1..9}` (where $k$ is the required combination size) and filtering for those summing to `n` explores branches whose running sum has already overshot `n` (for example, continuing from `[1, 2, 5]` when `n = 7`).

Two invariants work together to prune infeasible branches immediately, where `remaining` is the leftover sum needed to reach `n` and `start` is the smallest digit still eligible:
1. **Ascending-candidate monotonic pruning:** Because the loop iterates candidate digit `i` in strictly ascending order `start..9`, as soon as `remaining - i < 0`, every subsequent candidate digit `j > i` also satisfies `remaining - j < 0`. Executing `break` discards the entire remaining suffix `i..9` in $O(1)$ time.
2. **Conjoined leaf invariant:** A path is recorded if and only if *both* `curr.size == k` and `remaining == 0` hold simultaneously, while recursing with `i + 1` enforces distinctness (`1..9` each used at most once) and canonical sorted order.

<div class="callout keyidea">
<span class="label">Key idea</span>

Iterating candidates in strictly ascending order turns the first `remaining - i < 0` check into a loop-terminating `break` rather than a `continue`. Paired with the dual base condition `curr.size == k && remaining == 0`, this prunes every overshooting subtree immediately.

</div>

```kotlin
fun dfs(k, remaining, start, result, curr = mutableListOf()) {
    if (curr.size == k && remaining == 0) {
        result.add(curr.toList())
        return
    }

    for (i in start..9) {
        if (remaining - i < 0) break        // prune: too big
        curr.add(i)
        dfs(k, remaining - i, i + 1, result, curr)
        curr.removeLast()                   // undo
    }
}
```

For `k = 3, n = 7`, the state table below tracks how `remaining` and `start` prune the search tree to isolate `[1, 2, 4]`:

| `curr` | `start` | `remaining` | Candidate `i` | `remaining - i` | Action |
|--------|---------|-------------|---------------|-----------------|--------|
| `[]` | `1` | `7` | `1` | `6 >= 0` | Choose `1`, recurse `(start=2, rem=6)` |
| `[1]` | `2` | `6` | `2` | `4 >= 0` | Choose `2`, recurse `(start=3, rem=4)` |
| `[1, 2]` | `3` | `4` | `3` | `1 >= 0` | Choose `3`, recurse `(start=4, rem=1)` |
| `[1, 2, 3]` | `4` | `1` | `4` | `-3 < 0` | `break` immediately (prunes `4..9`) |
| `[1, 2]` | `3` | `4` | `4` | `0 == 0` | Choose `4`, recurse -> `size == 3 && rem == 0` -> **record `[1, 2, 4]`** |
| `[1, 2]` | `3` | `4` | `5` | `-1 < 0` | `break` immediately (prunes `5..9`) |

<div class="callout warn">
<span class="label">Boundary trap</span>

Because the base case checks `curr.size == k && remaining == 0`, a path that reaches `curr.size == k` with `remaining > 0` (such as `[1, 2, 3]` with `remaining = 1`) does not return early unless guarded by `if (curr.size == k) return` or pruned by `remaining - i < 0`. When `remaining` is large relative to `start`, adding an explicit `if (curr.size == k) return` guard prevents descending past depth `k`.

</div>

## Approach 1: Generate All Combinations and Filter

Generating all $\binom{9}{k}$ combinations and retaining those that sum to `n` is correct, but it explores branches whose partial sums have already exceeded `n`.

## Approach 2: Size and Sum Constraints with Early Pruning (Optimal)

```kotlin
class CombinationSum3 {
    /**
     * @param k how many numbers
     * @param n target sum
     * @return  all k distinct 1..9 numbers summing to n
     */
    fun combinationSum3(k: Int, n: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()
        dfs(k, n, 1, result)
        return result
    }

    fun dfs(
        k: Int,
        remaining: Int,
        start: Int,
        result: MutableList<List<Int>>,
        curr: MutableList<Int> = mutableListOf(),
    ) {
        if (curr.size == k && remaining == 0) {
            result.add(curr.toList())
            return
        }

        for (i in start..9) {
            if (remaining - i < 0) break        // prune: too big
            curr.add(i)
            dfs(k, remaining - i, i + 1, result, curr)
            curr.removeLast()                   // undo
        }
    }
}
```

```java
import java.util.*;

public class CombinationSumIII {
    /**
     * @param k how many numbers
     * @param n target sum
     * @return  all k distinct 1..9 numbers summing to n
     */
    public List<List<Integer>> combinationSum3(int k, int n) {
        List<List<Integer>> result = new ArrayList<>();
        dfs(k, n, 1, new ArrayList<>(), result);
        return result;
    }

    private void dfs(int k, int remaining, int start, List<Integer> cur, List<List<Integer>> result) {
        if (cur.size() == k && remaining == 0) {
            result.add(new ArrayList<>(cur));
            return;
        }

        for (int i = start; i <= 9; i++) {
            if (remaining - i < 0) break;       // prune: too big
            cur.add(i);
            dfs(k, remaining - i, i + 1, cur, result);
            cur.remove(cur.size() - 1);         // undo
        }
    }
}
```

```cpp
#include <vector>

class CombinationSumIII {
    void dfs(int k, int remaining, int start, std::vector<int>& cur,
             std::vector<std::vector<int>>& result) {
        if ((int)cur.size() == k && remaining == 0) {
            result.push_back(cur);
            return;
        }

        for (int i = start; i <= 9; i++) {
            if (remaining - i < 0) break;       // prune: too big
            cur.push_back(i);
            dfs(k, remaining - i, i + 1, cur, result);
            cur.pop_back();                     // undo
        }
    }

public:
    /**
     * @param k how many numbers
     * @param n target sum
     * @return  all k distinct 1..9 numbers summing to n
     */
    std::vector<std::vector<int>> combinationSum3(int k, int n) {
        std::vector<std::vector<int>> result;
        std::vector<int> cur;
        dfs(k, n, 1, cur, result);
        return result;
    }
};
```

```python
def combination_sum3(k: int, n: int) -> list[list[int]]:
    """
    @param k: how many numbers
    @param n: target sum
    @return:  all k distinct 1..9 numbers summing to n
    """
    result = []

    def dfs(start: int, remaining: int, cur: list[int]) -> None:
        if len(cur) == k and remaining == 0:
            result.append(cur[:])
            return

        for i in range(start, 10):
            if remaining - i < 0:
                break                       # prune: too big
            cur.append(i)
            dfs(i + 1, remaining - i, cur)
            cur.pop()                       # undo

    dfs(1, n, [])
    return result
```

```rust
impl Solution {
    /// @param k how many numbers
    /// @param n target sum
    /// @return  all k distinct 1..9 numbers summing to n
    pub fn combination_sum3(k: i32, n: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();

        fn dfs(k: i32, remaining: i32, start: i32, cur: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if cur.len() == k as usize && remaining == 0 {
                result.push(cur.clone());
                return;
            }

            for i in start..=9 {
                if remaining - i < 0 { break; }    // prune: too big
                cur.push(i);
                dfs(k, remaining - i, i + 1, cur, result);
                cur.pop();                         // undo
            }
        }

        dfs(k, n, 1, &mut Vec::new(), &mut result);
        result
    }
}
```

## Dry Run

**Input:** `k = 3`, `n = 7`.

```
dfs(1, 7, []):
  i=1: remaining 7-1=6.  cur=[1].  dfs(2, 6):
    i=2: rem 4.  cur=[1,2].  dfs(3, 4):
      i=3: rem 1.  cur=[1,2,3].  dfs(4, 1):
        i=4: rem 1-4<0 -> break (prune!).  size 3 but remaining 1 != 0 -> nothing.
      i=4: rem 0.  cur=[1,2,4].  dfs(5, 0):
        i=5: 0-5<0 break.  size 3, remaining 0 -> add [1,2,4] ✓
      i=5: rem -1 -> break.
  ... i=3 at top: [1,3]: 7-1-3=3: i=4 rem -1 break... nothing completes.
  i=2 at top: [2]: rem 5: i=3 -> rem 2: i=4 rem -2 break; size 2.  nothing (need size 3).
  ...

Output: [[1,2,4]] ✓
```

Both base-case conditions are required: `curr.size == k` enforces the exact count of elements, and `remaining == 0` enforces the exact target sum. The `break` statement terminates the `[1, 2, 3, ...]` subtree as soon as `remaining - i` becomes negative, because all subsequent candidates are strictly larger. For `k = 3, n = 9`, the same process yields `[[1, 2, 6], [1, 3, 5], [2, 3, 4]]`.

## Complexity

Let $k$ denote the target combination size ($1 \le k \le 9$) and $C(9, k) = \binom{9}{k}$ denote the number of $k$-element subsets of `{1..9}`.

**Time.** Bounded by the number of $k$-combinations from the 9 fixed digits:

$$
T(k) = O(C(9, k))
$$

Because the candidate alphabet `{1..9}` has constant size 9 and `remaining - i < 0` prunes overshooting branches via `break`, at most $\binom{9}{k} \le 126$ leaves can ever be reached.

**Space.** Recursion stack depth and current path storage (excluding the returned output list):

$$
S(k) = O(k)
$$

Both `curr` and the active call stack hold at most $k$ chosen digits along any root-to-leaf path.

## Variants and Follow-Ups

- **Combination Sum** ([12.8](combination-sum.md)): Permits unlimited reuse of each candidate (`i` rather than `i + 1`) with no size restriction.
- **Combinations** ([12.12](combinations.md)): Enforces the size constraint without a target sum.
- **Follow-up question:** Why use `break` rather than `continue`? Because the candidate range `start..9` is strictly increasing, once `i` exceeds `remaining`, every subsequent candidate also exceeds `remaining`. Using `break` exits the loop immediately, whereas `continue` would evaluate every remaining invalid candidate unnecessarily.
