# Number of Arithmetic Triplets

> **Source:** [`src/main/kotlin/array/twopointer/NumberOfArithmaticTriplet.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/twopointer/NumberOfArithmaticTriplet.kt)
> **Pattern:** hash set lookup / three-pointer scan · **Core page**

## The Problem

Given a $0$-indexed, **strictly increasing** integer array `nums` and a positive integer `diff`, a triplet of indices $(i, j, k)$ is an **arithmetic triplet** if all of the following conditions hold:

1. $i < j < k$,
2. $\text{nums}[j] - \text{nums}[i] = \text{diff}$,
3. $\text{nums}[k] - \text{nums}[j] = \text{diff}$.

Return the total number of unique arithmetic triplets.

- Constraints: $3 \le n \le 200$, $0 \le \text{nums}[i] \le 200$, $1 \le \text{diff} \le 50$, and `nums` is strictly increasing.

## Examples

```
Example 1
Input:  nums = [0, 1, 4, 6, 7, 10], diff = 3
Output: 2
Explanation:
  (1, 2, 4) -> nums values (1, 4, 7): 4 - 1 = 3 and 7 - 4 = 3.
  (2, 4, 5) -> nums values (4, 7, 10): 7 - 4 = 3 and 10 - 7 = 3.

Example 2
Input:  nums = [4, 5, 6, 7, 8, 9], diff = 2
Output: 2
Explanation:
  (0, 2, 4) -> nums values (4, 6, 8).
  (1, 3, 5) -> nums values (5, 7, 9).
```

<figure>
<img src="../figures/ch03_number_of_arithmetic_triplets.svg" alt="Number of Arithmetic Triplets diagram"/>
</figure>

## Intuition

Consider `nums = [0, 1, 4, 6, 7, 10]` with `diff = 3`. Instead of searching for three indices $(i, j, k)$ simultaneously, anchor the **largest** element $x = \text{nums}[k]$ of a candidate triplet. If $x = 7$ is the third element of a valid triplet with common difference `3`, the other two values are uniquely determined: the middle element must be $7 - 3 = 4$ and the first element must be $7 - 6 = 1$. Both `4` and `1` appear in `nums`, so `7` completes one triplet `(1, 4, 7)`. Next, for $x = 10$, the required predecessors are `7` and `4`, both present in `nums`, completing `(4, 7, 10)`.

Two properties of the input turn this value check into an exact bijection with index triplets $(i, j, k)$:

1. **Strict monotonicity implies uniqueness:** Because `nums` is strictly increasing, every value $v$ occurs at most once. Thus, if $x - 2 \cdot \text{diff}$ and $x - \text{diff}$ belong to the set $S = \{\text{nums}[0], \dots, \text{nums}[n - 1]\}$, their indices $i$ and $j$ are unique.
2. **Order preservation:** Since $\text{diff} > 0$, we have $x - 2 \cdot \text{diff} < x - \text{diff} < x$. Because `nums` is strictly increasing, smaller values occupy strictly smaller indices, guaranteeing $i < j < k$ automatically without storing or comparing indices.

Therefore, the number of arithmetic triplets equals the number of elements $x \in \text{nums}$ such that both $x - \text{diff} \in S$ and $x - 2 \cdot \text{diff} \in S$.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because <code>nums</code> is strictly increasing and <code>diff &gt; 0</code>, any element <code>x</code> uniquely determines the entire arithmetic triplet <code>(x - 2 * diff, x - diff, x)</code> and automatically preserves index order <code>i &lt; j &lt; k</code>. Storing all elements in a hash set reduces the problem from three nested loops to a single linear pass of <code>O(1)</code> membership lookups.

</div>

The table below traces each candidate third element `x` on `nums = [0, 1, 4, 6, 7, 10]`, `diff = 3`, with `seen = {0, 1, 4, 6, 7, 10}`:

| Element `x` | `x - diff` | `x - 2 * diff` | Both in `seen`? | Triplet found | `count` |
|---|---|---|---|---|---|
| `0` | `-3` | `-6` | `false` | none | `0` |
| `1` | `-2` | `-5` | `false` | none | `0` |
| `4` | `1` | `-2` | `false` | none | `0` |
| `6` | `3` | `0` | `false` | none | `0` |
| `7` | `4` | `1` | `true` | `(1, 4, 7)` | `1` |
| `10` | `7` | `4` | `true` | `(4, 7, 10)` | `2` |

<div class="callout warn">
<span class="label">Strict-Increase Assumption</span>

The hash-set membership shortcut relies on every element appearing at most once and in ascending order. If duplicates were permitted (non-decreasing `nums`), a single value triple `(x - 2 * diff, x - diff, x)` could correspond to <code>freq[x - 2*diff] * freq[x - diff] * freq[x]</code> distinct index triplets, requiring a frequency map rather than a plain set.

</div>

## Approach 1: Baseline (Triple Nested Loop)

Iterating over all triples of indices $0 \le i < j < k < n$ and checking `nums[j] - nums[i] == diff && nums[k] - nums[j] == diff` directly tests every candidate in $O(n^3)$ time and $O(1)$ auxiliary space. While feasible for $n \le 200$ (at most $\binom{200}{3} \approx 1.3 \times 10^6$ iterations), it fails to exploit either the fixed common difference or the sorted order.

## Approach 2: Hash Set Membership Lookup (Optimal)

```kotlin
class NumberOfArithmaticTriplet {
    fun arithmeticTriplets(nums: IntArray, diff: Int): Int {
        var count = 0
        val seen = nums.toSet()

        for (x in nums) {
            if (seen.contains(x - diff) && seen.contains(x - 2 * diff)) {
                count++
            }
        }

        return count
    }
}
```

```java
import java.util.HashSet;
import java.util.Set;

public class NumberOfArithmeticTriplets {
    public int arithmeticTriplets(int[] nums, int diff) {
        Set<Integer> seen = new HashSet<>();

        for (int x : nums) {
            seen.add(x);
        }

        int count = 0;

        for (int x : nums) {
            if (seen.contains(x - diff) && seen.contains(x - 2 * diff)) {
                count++;
            }
        }

        return count;
    }
}
```

```cpp
#include <unordered_set>
#include <vector>

class NumberOfArithmeticTriplets {
public:
    int arithmeticTriplets(const std::vector<int>& nums, int diff) {
        std::unordered_set<int> seen(nums.begin(), nums.end());
        int count = 0;

        for (int x : nums) {
            if (seen.count(x - diff) && seen.count(x - 2 * diff)) {
                count++;
            }
        }

        return count;
    }
};
```

```python
def arithmetic_triplets(nums: list[int], diff: int) -> int:
    seen = set(nums)
    count = 0

    for x in nums:
        if (x - diff) in seen and (x - 2 * diff) in seen:
            count += 1

    return count
```

```rust
use std::collections::HashSet;

impl Solution {
    pub fn arithmetic_triplets(nums: Vec<i32>, diff: i32) -> i32 {
        let seen: HashSet<i32> = nums.iter().map(|&x| x).collect();
        let mut count = 0;

        for &x in &nums {
            if seen.contains(&(x - diff)) && seen.contains(&(x - 2 * diff)) {
                count += 1;
            }
        }

        count
    }
}
```

## Dry Run

**Input:** `nums = [0, 1, 4, 6, 7, 10]`, `diff = 3`. `seen = {0, 1, 4, 6, 7, 10}`.

```
x=0:  need -3, -6 -> miss      -> count=0
x=1:  need -2, -5 -> miss      -> count=0
x=4:  need  1, -2 -> miss      -> count=0
x=6:  need  3,  0 -> miss      -> count=0
x=7:  need  4,  1 -> both hit  -> count=1
x=10: need  7,  4 -> both hit  -> count=2
done -> return 2
```

## Complexity

**Time.** Inserting all $n$ elements into the hash set takes $O(n)$ expected time, and checking two hash-set lookups for each of the $n$ elements takes $O(n)$ expected time:

$$
T(n) = O(n)
$$

**Space.** Storing all $n$ distinct integers in the hash set requires $O(n)$ auxiliary space. (An alternative three-pointer scan achieves $O(n)$ time with $O(1)$ space by advancing pointers `i`, `j`, and `k` monotonically across the sorted array.)

## Variants and Follow-Ups

- **$O(1)$-Space Three-Pointer Scan:** Because `nums` is sorted, maintaining three monotone pointers `i`, `j`, and `k` (advancing `j` while `nums[j] < nums[i] + diff` and advancing `k` while `nums[k] < nums[j] + diff`) counts all triplets in $O(n)$ worst-case time and $O(1)$ auxiliary space.
- **Arithmetic Subsequences of Arbitrary Length $L$:** Storing a DP map `len[x] = len.getOrDefault(x - diff, 0) + 1` counts all arithmetic progressions of length at least $L$ in $O(n)$ time by incrementing the answer whenever `len[x] >= L`.
- **Unsorted Input with Arbitrary `diff`:** When `nums` is not sorted and `diff` is unconstrained (as in Arithmetic Slices II), a dynamic programming table `dp[i][d]` indexed by ending position and difference counts all arithmetic subsequences in $O(n^2)$ time.
