# 1.11 Kth Missing Positive Number

> **Source:** [`src/main/kotlin/binarysearch/KThMissingPositiveNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/KThMissingPositiveNumber.kt)
> **Pattern:** index-space counting + lower bound · **Core page**

## The Problem

Given a **strictly increasing** array `arr` of positive integers, find the **`k`-th missing positive integer**. Missing integers are counted upward starting from `1`, excluding all values present in `arr`.

- Constraints: $1 \le n \le 10^4$, $1 \le k \le 10^4$, strictly increasing `arr`.

## Examples

```
Input:  arr = [2, 3, 4, 7, 11], k = 5
Output: 9
Explanation: The missing positives are 1, 5, 6, 8, 9, 10, ...; the 5th is 9.

Input:  arr = [1, 2, 3, 4], k = 2
Output: 6
Explanation: The missing positives are 5, 6, 7, ...; the 2nd is 6.
```

<figure>
<img src="../figures/ch01_kth_missing_positive_number.svg" alt="Kth Missing Positive Number diagram"/>
</figure>

## Intuition: Counting Missing Integers Before Each Index

Look at `arr = [2, 3, 4, 7, 11]` with `k = 5`. If no positive integers were missing, index `0` would hold `1`, index `3` would hold `4`, and index `4` would hold `5`. Instead, `arr[3] = 7`, which exceeds its ideal value `4` by `7 - 4 = 3`, immediately revealing that exactly `3` positive integers (`1, 5, 6`) are missing before index `3`. At index `4`, `arr[4] = 11` exceeds `5` by `11 - 5 = 6`, meaning `6` integers are missing before index `4`. Because `3 < 5 <= 6`, the 5th missing integer must lie between `arr[3] = 7` and `arr[4] = 11`, with exactly `4` array elements preceding it, so the answer is `4 + 5 = 9`.

Scanning integers upward from `1` while skipping elements of `arr` takes $O(n + k)$ time, scaling linearly with both the array length and the ordinal $k$. A tighter $O(\log n)$ solution follows from computing the exact count of missing positive integers before any index `i` in $O(1)$ time.

For any array index $i \in [0, n - 1]$, define the **missing count before index `i`**:

$$
\text{missing}(i) = arr[i] - (i + 1)
$$

In the closed integer range $1 \ldots arr[i]$, there are `arr[i]` positive integers in total, of which `i + 1` are present in the array (at indices $0 \ldots i$). The remaining `arr[i] - (i + 1)` integers are missing, so evaluating this single subtraction at `mid` tells the search whether the $k$-th missing integer lies before or after `mid`.

Because `arr` is strictly increasing, $\text{missing}(i)$ is **non-decreasing** in `i`: advancing from $i$ to $i + 1$ increases the missing count by $arr[i + 1] - arr[i] - 1 \ge 0$. Consequently, the predicate $P(i) = (\text{missing}(i) \ge k)$ is **monotone** (`false`, ..., `false`, `true`, ..., `true`), matching Template A from [1.0](pattern-primer.md): when `missing(mid) < k`, too few integers are missing so `left` advances to `mid + 1`; otherwise `right` contracts to `mid`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Let <code>i*</code> be the first index satisfying <code>missing(i*) &gt;= k</code>. Every element in <code>arr[0 .. i* - 1]</code> lies strictly below the <code>k</code>-th missing integer, while every element from <code>arr[i*]</code> onward lies strictly above it. Therefore, the positive integers up to the answer consist of exactly <code>i*</code> present elements and <code>k</code> missing elements, collapsing the answer to the closed form <code>i* + k</code>.

</div>

Algebraically, letting $i^{\star}$ be the converged boundary index (`left` after the loop ends), the $k$-th missing integer sits $\text{missing}(i^{\star}) - k + 1$ units below `arr[i^*]`. Substituting $arr[i^{\star}] = \text{missing}(i^{\star}) + i^{\star} + 1$ cancels $\text{missing}(i^{\star})$ identically:

$$
arr[i^{\star}] - (\text{missing}(i^{\star}) - k + 1) = (i^{\star} + 1 + \text{missing}(i^{\star})) - \text{missing}(i^{\star}) + k - 1 = i^{\star} + k
$$

In code, this cancellation means the function never needs to index back into `arr` after the loop terminates; it returns `left + k` directly, even when `left == arr.size`.

The table below shows the derived $\text{missing}(i)$ array and Template A convergence for `arr = [2, 3, 4, 7, 11]`, `k = 5`:

| Index `i` | `arr[i]` | `i + 1` | `missing(i) = arr[i] - (i + 1)` | `missing(i) >= 5`? |
|---|---|---|---|---|
| `0` | `2` | `1` | `1` | `false` |
| `1` | `3` | `2` | `1` | `false` |
| `2` | `4` | `3` | `1` | `false` |
| `3` | `7` | `4` | `3` | `false` |
| `4` | `11` | `5` | `6` | `true` (`i* = 4` -> `4 + 5 = 9`) |

<div class="callout warn">
<span class="label">Boundary Condition</span>

Initialize <code>right = arr.size</code> (half-open upper bound) rather than <code>arr.size - 1</code>. When <code>k &gt; missing(n - 1)</code> (the <code>k</code>-th missing integer lies past the end of <code>arr</code>, as in <code>arr = [1, 2, 3, 4]</code>, <code>k = 2</code>), the loop converges to <code>left == n</code> without reading out of bounds, and the same formula <code>left + k = n + k</code> produces the exact answer with zero special cases.

</div>

## Approach 1: Linear Scan

Iterate `v = 1, 2, ...`, skipping values present in `arr` and counting missing integers until reaching `k`. This requires $O(n + k)$ time. For `arr = [1, 2, 3, ..., 10000]` and `k = 10000`, a linear scan inspects 20,000 values, whereas binary search completes in 14 probes.

## Approach 2: Binary Search on the Missing Count (Optimal)

```kotlin
/**
 * @param arr the strictly increasing array of positive integers
 * @param k   the ordinal (1-based) of the missing positive integer to return
 * @return    the k-th missing positive integer
 */
fun findKthPositive(arr: IntArray, k: Int): Int {
    var (left, right) = 0 to arr.size

    while (left < right) {
        val mid = left + (right - left) / 2
        val missingCount = arr[mid] - (mid + 1)   // missing positives before index mid

        when {
            missingCount < k -> left = mid + 1    // not enough missing yet -> look right
            else             -> right = mid       // k-th missing is at or before mid
        }
    }
    return left + k   // the closed-form answer (see intuition for the proof)
}
```

```java
public class KthMissingPositiveNumber {
    /**
     * @param arr the strictly increasing array of positive integers
     * @param k   the ordinal (1-based) of the missing positive integer to return
     * @return    the k-th missing positive integer
     */
    public int findKthPositive(int[] arr, int k) {
        int left = 0, right = arr.length;

        while (left < right) {
            int mid = left + (right - left) / 2;
            int missingCount = arr[mid] - (mid + 1);
            if (missingCount < k) left = mid + 1;
            else right = mid;
        }

        return left + k;
    }
}
```

```cpp
#include <vector>

class KthMissingPositiveNumber {
public:
    /**
     * @param arr the strictly increasing array of positive integers
     * @param k   the ordinal (1-based) of the missing positive integer to return
     * @return    the k-th missing positive integer
     */
    int findKthPositive(const std::vector<int>& arr, int k) {
        int left = 0, right = (int)arr.size();

        while (left < right) {
            int mid = left + (right - left) / 2;
            int missingCount = arr[mid] - (mid + 1);
            if (missingCount < k) left = mid + 1;
            else right = mid;
        }

        return left + k;
    }
};
```

```python
def find_kth_positive(arr: list[int], k: int) -> int:
    """
    @param arr: the strictly increasing array of positive integers
    @param k:   the ordinal (1-based) of the missing positive integer to return
    @return:    the k-th missing positive integer
    """
    left, right = 0, len(arr)

    while left < right:
        mid = left + (right - left) // 2
        missing = arr[mid] - (mid + 1)     # missing positives before index mid
        if missing < k:
            left = mid + 1
        else:
            right = mid

    return left + k
```

```rust
impl Solution {
    /// @param arr the strictly increasing array of positive integers
    /// @param k   the ordinal (1-based) of the missing positive integer to return
    /// @return    the k-th missing positive integer
    pub fn find_kth_positive(arr: Vec<i32>, k: i32) -> i32 {
        let (mut left, mut right) = (0usize, arr.len());

        while left < right {
            let mid = left + (right - left) / 2;
            let missing = arr[mid] - (mid as i32 + 1);
            if missing < k {
                left = mid + 1;
            } else {
                right = mid;
            }
        }
        left as i32 + k
    }
}
```

## Dry Run

**Input:** `arr = [2, 3, 4, 7, 11]`, `k = 5`

```
left=0  right=5  mid=2  missing(2) = 4 - 3 = 1  < 5 -> left=3
left=3  right=5  mid=4  missing(4) = 11 - 5 = 6 ≥ 5 -> right=4
left=3  right=4  mid=3  missing(3) = 7 - 4 = 3  < 5 -> left=4
left=4  right=4  -> return 4 + 5 = 9 ✓
```

Verification table of `missing(i)`:

| i | arr[i] | missing(i) = arr[i] − (i+1) | running missing list |
|---|---|---|---|
| 0 | 2 | 1 | {1} |
| 1 | 3 | 1 | {1} |
| 2 | 4 | 1 | {1} |
| 3 | 7 | 3 | {1, 5, 6} |
| 4 | 11 | 6 | {1, 5, 6, 8, 9} |

The 5th missing integer is `9`, which equals `i* + k = 4 + 5`. Index `4` is the first position where `missing(i) >= 5`, and the closed form converts that boundary index into the target integer.

**Append case:** `arr = [1, 2, 3, 4]`, `k = 2`. Every `missing(i)` equals `0`, so the search advances `left` to `4`:

```
left=0  right=4  mid=2  missing=0 < 2 -> left=3
left=3  right=4  mid=3  missing=0 < 2 -> left=4
return 4 + 2 = 6 ✓
```

## Complexity

**Time.** The lower-bound search halves an index space of size $n$:

$$
T(n) = O(\log n)
$$

**Space.** $O(1)$.

## Variants and Follow-Ups

- **Find First And Last Position** ([1.3](find-first-and-last-position.md)) and **Search Insert Position** ([1.18](search-insert-position.md)): Apply the same lower-bound binary search to value-comparison predicates.
- **Follow-up question:** *"Prove that $\text{missing}(i)$ is non-decreasing."* Strict monotonicity of `arr` gives $arr[i + 1] \ge arr[i] + 1$, which implies $arr[i + 1] - (i + 2) \ge arr[i] - (i + 1)$.
- **Follow-up question:** *"What happens when `k` exceeds the number of missing elements before `arr[n - 1]`?"* Initializing the exclusive upper bound to `right = arr.size` allows the loop to terminate with `left == n`. Because all `n` array elements precede the answer, the $k$-th missing integer is `n + k`, handled by the same return expression without additional branching.
