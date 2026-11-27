# 12.12 Combinations

> **Source**: [`src/main/kotlin/array/Combinatorics/Combinations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/Combinatorics/Combinations.kt)
> **Pattern**: k-sized subset backtrack · **Core page**

## The Problem

Given two positive integers `n` and `k`, return all possible combinations of exactly `k` distinct integers chosen from the inclusive range `[1, n]`. Each combination is an unordered subset (so `[1, 2]` and `[2, 1]` represent the same combination and only one is emitted), and combinations are returned in lexicographic order. In total, there are $\binom{n}{k} = \frac{n!}{k!(n-k)!}$ combinations.

- Constraints: $1 \le k \le n \le 20$.

## Examples

```
Input:  n = 4, k = 2
Output: [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]
Explanation: Selecting 2 distinct integers from {1, 2, 3, 4} produces C(4, 2) = 6 pairs.
             Pairing 1 with {2, 3, 4} yields [1, 2], [1, 3], [1, 4]; pairing 2 with
             {3, 4} yields [2, 3], [2, 4]; pairing 3 with {4} yields [3, 4].
```

```
Input:  n = 3, k = 3
Output: [[1, 2, 3]]
Explanation: When k equals n, every integer in {1, 2, 3} must be selected, producing
             exactly C(3, 3) = 1 combination: [1, 2, 3].
```

<figure>
<img src="../figures/ch12_combinations.svg" alt="Combinations diagram"/>
</figure>

## Intuition: The Subsets Backtrack with a Size Cap

Picture selecting `k = 2` numbers from `1..4` (`n = 4`). After picking `1` as the first element, the second element only needs to come from `{2, 3, 4}`, yielding `[1, 2]`, `[1, 3]`, and `[1, 4]`. As soon as `current` reaches length `2`, recursion stops immediately rather than extending `[1, 2]` into `[1, 2, 3]`. Unwinding then picks `2` and pairs it only with `{3, 4}` to emit `[2, 3]` and `[2, 4]`, and finally picks `3` with `4` to emit `[3, 4]`.

Generating all $2^n$ subsets from [12.1](subsets.md) and retaining only those of length `k` wastes exponential work whenever `k` is small or close to `n`: for $n = 20$ and $k = 2$, the power-set baseline constructs $2^{20} = 1{,}048{,}576$ subsets to emit only $\binom{20}{2} = 190$ pairs.

The structural invariant that restricts the search strictly to $k$-element combinations is a **depth-bounded strictly increasing sequence**: every $k$-combination chosen from $\{1, \dots, n\}$ is uniquely represented by $k$ selected integers $x_1, x_2, \dots, x_k$ satisfying:

$$
1 \le x_1 < x_2 < \dots < x_k \le n
$$

In the algorithm, the base guard `if (current.size == k)` truncates every path at depth `k`, while passing `i + 1` as the next `start` forces each subsequent choice to be strictly larger than the previous one, eliminating unordered duplicates such as `[2, 1]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Replacing the per-node recording rule of [12.1](subsets.md) with a leaf guard (`current.size == k`) truncates the recursion tree at depth `k`. Passing `i + 1` enforces strictly increasing selections, yielding every combination in lexicographic order without deduplication.

</div>

```kotlin
fun combine(start: Int, n: Int, k: Int, current: MutableList<Int>) {
    if (current.size == k) {
        result.add(current.toList())
        return
    }

    for (i in start..n) {
        current.add(i)
        combine(i + 1, n, k, current)
        current.removeLast()
    }
}
```

For `n = 4, k = 2`, the intermediate state table traces how `start` and `current` advance across the search tree:

| Call `combine(start, current)` | Loop `i` | Buffer After Choose | Depth Reached | Output Emitted |
|--------------------------------|----------|---------------------|---------------|----------------|
| `combine(1, [])` | `1` | `[1]` | `1 < 2` | recurse `start = 2` |
| `combine(2, [1])` | `2, 3, 4` | `[1,2]`, `[1,3]`, `[1,4]` | `2 == k` | `[1,2]`, `[1,3]`, `[1,4]` |
| `combine(1, [])` | `2` | `[2]` | `1 < 2` | recurse `start = 3` |
| `combine(3, [2])` | `3, 4` | `[2,3]`, `[2,4]` | `2 == k` | `[2,3]`, `[2,4]` |
| `combine(1, [])` | `3` | `[3]` | `1 < 2` | recurse `start = 4` -> `[3,4]` |
| `combine(1, [])` | `4` | `[4]` | `1 < 2` | `start = 5 > 4` -> loop empty, unwind |

<div class="callout warn">
<span class="label">Suffix-capacity optimization</span>

At depth `current.size`, the search still needs `need = k - current.size` elements. If `i > n - need + 1`, fewer than `need` candidates remain in `i..n`, so no valid completion exists (for example, `i = 4` at depth `0` when `k = 2`). Tightening the upper bound from `n` to `n - (k - current.size) + 1` prunes all dead tail branches without altering correctness.

</div>

## Approach 1: Size-Capped Backtracking (Optimal)

```kotlin
class Combinations {
    /**
     * @param n upper bound
     * @param k combination size
     * @return  all k-combinations of 1..n
     */
    fun combine(n: Int, k: Int): List<List<Int>> {
        val result = mutableListOf<List<Int>>()

        fun combine(start: Int, current: MutableList<Int>) {
            if (current.size == k) {
                result.add(current.toList())
                return
            }

            for (i in start..n) {
                current.add(i)
                combine(i + 1, current)
                current.removeLast()
            }
        }

        combine(1, mutableListOf())
        return result
    }
}
```

```java
import java.util.*;

public class Combinations {
    private int n, k;
    private List<List<Integer>> result = new ArrayList<>();

    private void backtrack(int start, List<Integer> current) {
        if (current.size() == k) {
            result.add(new ArrayList<>(current));
            return;
        }

        for (int i = start; i <= n; i++) {
            current.add(i);
            backtrack(i + 1, current);
            current.remove(current.size() - 1);
        }
    }

    /**
     * @param n upper bound
     * @param k combination size
     * @return  all k-combinations of 1..n
     */
    public List<List<Integer>> combine(int n, int k) {
        this.n = n;
        this.k = k;
        result = new ArrayList<>();
        backtrack(1, new ArrayList<>());
        return result;
    }
}
```

```cpp
#include <vector>

class Combinations {
    int n, k;
    std::vector<std::vector<int>> result;

    void backtrack(int start, std::vector<int>& current) {
        if ((int)current.size() == k) {
            result.push_back(current);
            return;
        }

        for (int i = start; i <= n; i++) {
            current.push_back(i);
            backtrack(i + 1, current);
            current.pop_back();
        }
    }

public:
    /**
     * @param n upper bound
     * @param k combination size
     * @return  all k-combinations of 1..n
     */
    std::vector<std::vector<int>> combine(int n, int k) {
        this->n = n;
        this->k = k;
        backtrack(1, std::vector<int>());
        return result;
    }
};
```

```python
def combine(n: int, k: int) -> list[list[int]]:
    """
    @param n: upper bound
    @param k: combination size
    @return:  all k-combinations of 1..n
    """
    result = []

    def backtrack(start: int, current: list[int]) -> None:
        if len(current) == k:
            result.append(current[:])
            return

        for i in range(start, n + 1):
            current.append(i)
            backtrack(i + 1, current)
            current.pop()

    backtrack(1, [])
    return result
```

```rust
impl Solution {
    /// @param n upper bound
    /// @param k combination size
    /// @return  all k-combinations of 1..n
    pub fn combine(n: i32, k: i32) -> Vec<Vec<i32>> {
        let mut result = Vec::new();

        fn backtrack(n: i32, k: i32, start: i32, cur: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if cur.len() == k as usize {
                result.push(cur.clone());
                return;
            }

            for i in start..=n {
                cur.push(i);
                backtrack(n, k, i + 1, cur, result);
                cur.pop();
            }
        }

        backtrack(n, k, 1, &mut Vec::new(), &mut result);
        result
    }
}
```

## Dry Run

**Input:** `n = 4`, `k = 2`.

```
backtrack(1, []): i=1 -> [1] -> backtrack(2): i=2 -> [1,2] (add).  i=3 -> [1,3].  i=4 -> [1,4].
i=2 -> [2] -> [2,3], [2,4].  i=3 -> [3,4].  i=4 -> [4]? no more.
Output: [[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]] ✓
```

## Complexity

Let $n$ be the upper bound of `1..n`, $k$ be the target combination size, and $C(n, k) = \binom{n}{k}$ be the number of $k$-element subsets of $n$ elements.

**Time.** There are $C(n, k)$ valid combinations, each requiring $O(k)$ time to copy `current` into `result`:

$$
T(n, k) = O(k \cdot C(n, k))
$$

Each leaf at depth `k` clones a list of $k$ integers, which dominates the work across internal nodes.

**Space.** Recursion stack depth and current path storage (excluding the returned output list):

$$
S(n, k) = O(k)
$$

Because recursion terminates as soon as `current.size == k`, both the call stack and `current` hold at most $k$ entries at any instant.

## Variants and Follow-Ups

- **Subsets** ([12.1](subsets.md)): Collects subsets of all sizes without a fixed length cap.
- **Combination Sum** ([12.8](combination-sum.md)): Replaces the size cap with a target-sum constraint.
- **Follow-up question:** Why does passing `i + 1` prevent duplicates? Because a combination is unordered, requiring strictly increasing selections ensures that each subset is generated exactly once in canonical sorted order. The `start` parameter maintains the invariant that no smaller element is selected later.
