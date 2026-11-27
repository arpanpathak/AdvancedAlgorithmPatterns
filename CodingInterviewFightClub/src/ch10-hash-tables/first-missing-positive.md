# 10.10 First Missing Positive

> **Source:** [`src/main/kotlin/array/hashtable/FirstMissingPositive.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/FirstMissingPositive.kt) (+ `array/hashtable/FindMissingPositive.kt`)
> **Pattern:** index-as-memo marking · **Core page**

## The Problem

Given an unsorted integer array `nums` of length $n$, return the smallest strictly positive integer that does not appear in `nums`. The algorithm must execute in $O(n)$ time and $O(1)$ auxiliary space, precluding both auxiliary hash sets and comparison-based sorting.

- Constraints: $1 \le n \le 5 \times 10^5$; array elements fit in 32-bit signed integers (`Int`).

## Examples

```
Example 1
Input:  nums = [1, 2, 0]
Output: 3
Explanation:
  The positive integers present in nums are {1, 2} (0 is not strictly positive).
  Checking 1, 2, 3 in ascending order, 3 is the smallest positive integer absent.

Example 2
Input:  nums = [3, 4, -1, 1]
Output: 2
Explanation:
  Ignoring -1, the positive integers present are {1, 3, 4}.
  1 is present, while 2 is missing, so the smallest missing positive integer is 2.

Example 3
Input:  nums = [7, 8, 9, 11, 12]
Output: 1
Explanation:
  Every element exceeds 1, so 1 itself is absent from nums.
  Therefore, the smallest missing positive integer is 1.
```

<figure>
<img src="../figures/ch10_first_missing_positive.svg" alt="First Missing Positive diagram"/>
</figure>

## Intuition: Bounding the Answer and Encoding Presence in Place

Consider `nums = [3, 4, -1, 1]` of length `n = 4`. With only `4` entries, the smallest missing positive integer must lie in `{1, 2, 3, 4, 5}`: either all of `1..4` are present (making the answer `5`), or at least one of `1..4` is missing. To mark which values in `1..4` appear without allocating an extra array, first replace non-positive entries like `-1` with `5` (`[3, 4, 5, 1]`), then negate the entry at index `v - 1` for each seen value `v` in `1..4` (`[-3, 4, -5, -1]`). Index `1` stays positive (`4 > 0`), immediately revealing that `1 + 1 = 2` is the smallest missing positive integer.

Standard baselines each violate one of the two strict resource bounds. Comparison-based sorting groups duplicates and exposes the first gap in a subsequent linear pass, but requires $\Omega(n \log n)$ time and violates the $O(n)$ time budget. Inserting all elements into an auxiliary hash set resolves membership queries for $1, 2, \dots, n + 1$ in $O(n)$ expected time, but allocates $\Theta(n)$ auxiliary memory and violates the $O(1)$ space constraint. Achieving $O(n)$ time and $O(1)$ auxiliary space simultaneously requires repurposing the input array `nums` itself as a direct-address hash table.

Because `nums` contains exactly $n$ elements, the pigeonhole principle guarantees that the smallest missing positive integer lies in the closed interval $[1, n + 1]$. Any element $x$ outside this range ($x \le 0$ or $x > n$) cannot be the smallest missing positive integer and does not need to be marked. In the algorithm, this bound lets indices $0 \dots n - 1$ serve as an in-place presence table for values $1 \dots n$ across three linear passes, using the sign bit of `nums[v - 1]` to record whether value $v$ appeared:

1. **Sanitization:** replace every non-positive element (`nums[i] <= 0`) with the sentinel value $n + 1$, which lies strictly outside the markable range $1 \dots n$.
2. **Sign marking:** for each element `nums[i]`, recover its original magnitude $v = |\text{nums}[i]|$; if $1 \le v \le n$, ensure `nums[v - 1]` is negative so that index `v - 1` records the presence of value $v$.
3. **First-positive scan:** locate the smallest index `i` for which `nums[i] > 0`, which indicates that `i + 1` was never marked and is therefore the smallest missing positive integer; if all $n$ entries are negative, return $n + 1$.

<div class="callout keyidea">
<span class="label">Key idea</span>

The pigeonhole bound restricts the answer to $[1, n + 1]$, turning the $n$ indices $0 \dots n - 1$ of `nums` into a direct-address hash table for values $1 \dots n$. Sanitizing non-positive entries to $n + 1$ ensures every cell starts strictly positive, so Pass 2 can encode presence of $v \in [1, n]$ in the sign bit of `nums[v - 1]` while preserving original magnitudes via `abs(nums[i])`.

</div>

<div class="callout warn">
<span class="label">Sanitization and duplicate-marking traps</span>

Two subtle errors break in-place sign marking. First, omitting Pass 1 leaves original negative values indistinguishable from presence marks and leaves `0` entries unmarkable because `-0 == 0`. Second, negating `nums[v - 1]` unconditionally without checking `nums[v - 1] > 0` toggles the sign back to positive whenever value `v` appears an even number of times, erasing its presence record.

</div>

Encoding presence in the sign bit exploits a spare bit in every strictly positive entry so that `nums[v - 1] < 0` holds if and only if value `v` appeared in the input, generalizing the in-place marker-lane technique from [3.12](../ch03-arrays/set-matrix-zeroes.md) to a one-dimensional array. Sanitizing non-positive values prior to marking removes ambiguity between original negative inputs and negative presence marks: replacing every non-positive entry with $n + 1$ guarantees that all entries are strictly positive before Pass 2 begins and that no sanitized sentinel maps to a valid index in $1 \dots n$. Taking `abs(nums[i])` during Pass 2 is equally essential because an earlier iteration may already have negated `nums[i]` while marking another value; reading the absolute value recovers the original integer without losing data, and checking `nums[idx] > 0` before negating ensures idempotence when duplicate values appear.

The table below traces all three passes on `nums = [3, 4, -1, 1]` ($n = 4$, sentinel $n + 1 = 5$):

| Pass | Step | Value `v = \|nums[i]\|` | Target `idx = v - 1` | Array `nums` after step | State invariant |
|---|---|---|---|---|---|
| 1 (Sanitize) | All `i` | `-1 <= 0` | `i = 2` | `[3, 4, 5, 1]` | All entries strictly positive |
| 2 (Mark) | `i = 0` | `3` | `2` | `[3, 4, -5, 1]` | `3` marked at index `2` |
| 2 (Mark) | `i = 1` | `4` | `3` | `[3, 4, -5, -1]` | `4` marked at index `3` |
| 2 (Mark) | `i = 2` | `5` | Out of range | `[3, 4, -5, -1]` | Sentinel ignored |
| 2 (Mark) | `i = 3` | `1` | `0` | `[-3, 4, -5, -1]` | `1` marked at index `0` |
| 3 (Scan) | `i = 0` | `nums[0] = -3 < 0` | Present (`1`) | `[-3, 4, -5, -1]` | Continue |
| 3 (Scan) | `i = 1` | `nums[1] = 4 > 0` | Absent (`2`) | `[-3, 4, -5, -1]` | Return `2` |

An equivalent realization of the same array-as-hash-table invariant places each value $v \in [1, n]$ directly into index $v - 1$ via cyclic swaps, as illustrated below:

<figure>
<img src="../figures/ch10_first_missing_positive_trace.svg" alt="First Missing Positive: Cyclic Placement Using the Array as a Hash Table"/>
</figure>

## Approach 1: Auxiliary Hash Set ($O(n)$ Space)

Inserting all elements of `nums` into a hash set and scanning integers $1, 2, \dots, n + 1$ for the first absent value solves the problem in $O(n)$ expected time, but allocates $O(n)$ auxiliary memory and thus violates the constant-space requirement.

## Approach 2: In-Place Sign Marking (Optimal)

```kotlin
class FirstMissingPositive {
    /**
     * @param nums input array
     * @return     smallest positive integer missing from nums
     */
    fun firstMissingPositive(nums: IntArray): Int {
        val n = nums.size

        // Step 1: replace negatives and zeros with a placeholder > n
        for (i in nums.indices) {
            if (nums[i] <= 0) nums[i] = n + 1
        }

        // Step 2: mark presence by making nums[value - 1] negative
        for (i in nums.indices) {
            val num = kotlin.math.abs(nums[i])
            if (num in 1..n) {
                val idx = num - 1
                if (nums[idx] > 0) {
                    nums[idx] = -nums[idx]
                }
            }
        }

        // Step 3: first positive cell means its value was never seen
        for (i in nums.indices) {
            if (nums[i] > 0) return i + 1
        }
        return n + 1
    }
}
```

```java
public class FirstMissingPositive {
    /**
     * @param nums input array
     * @return     smallest positive integer missing from nums
     */
    public int firstMissingPositive(int[] nums) {
        int n = nums.length;

        for (int i = 0; i < n; i++)                        // sanitize non-positives
            if (nums[i] <= 0) nums[i] = n + 1;

        for (int i = 0; i < n; i++) {                      // mark presence via the sign
            int v = Math.abs(nums[i]);
            if (v >= 1 && v <= n && nums[v - 1] > 0) {
                nums[v - 1] = -nums[v - 1];
            }
        }

        for (int i = 0; i < n; i++)                        // first unmarked cell
            if (nums[i] > 0) return i + 1;
        return n + 1;
    }
}
```

```cpp
#include <vector>
#include <cstdlib>

class FirstMissingPositive {
public:
    /**
     * @param nums input array
     * @return     smallest positive integer missing from nums
     */
    int firstMissingPositive(std::vector<int>& nums) {
        int n = nums.size();

        for (int i = 0; i < n; i++)                        // sanitize non-positives
            if (nums[i] <= 0) nums[i] = n + 1;

        for (int i = 0; i < n; i++) {                      // mark presence via the sign
            int v = std::abs(nums[i]);
            if (v >= 1 && v <= n && nums[v - 1] > 0) {
                nums[v - 1] = -nums[v - 1];
            }
        }

        for (int i = 0; i < n; i++)                        // first unmarked cell
            if (nums[i] > 0) return i + 1;
        return n + 1;
    }
};
```

```python
def first_missing_positive(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     smallest positive integer missing from nums
    """
    n = len(nums)

    for i in range(n):                       # sanitize non-positives
        if nums[i] <= 0:
            nums[i] = n + 1

    for i in range(n):                       # mark presence via the sign
        v = abs(nums[i])
        if 1 <= v <= n and nums[v - 1] > 0:
            nums[v - 1] = -nums[v - 1]

    for i in range(n):                       # first unmarked cell
        if nums[i] > 0:
            return i + 1

    return n + 1
```

```rust
impl Solution {
    /// @param nums input array
    /// @return     smallest positive integer missing from nums
    pub fn first_missing_positive(nums: &mut Vec<i32>) -> i32 {
        let n = nums.len();

        for v in nums.iter_mut() {                       // sanitize non-positives
            if *v <= 0 { *v = n as i32 + 1; }
        }

        for i in 0..n {                                  // mark presence via the sign
            let v = nums[i].abs() as usize;
            if v >= 1 && v <= n && nums[v - 1] > 0 {
                nums[v - 1] = -nums[v - 1];
            }
        }

        for i in 0..n {                                  // first unmarked cell
            if nums[i] > 0 { return i as i32 + 1; }
        }
        n as i32 + 1
    }
}
```

## Dry Run

**Input:** `nums = [3,4,-1,1]`.

```
n = 4
sanitize: [3, 4, 5, 1]      (-1 -> n+1 = 5)

mark:
i=0: v=|3|=3 -> idx 2: nums[2]=5 > 0 -> nums[2] = -5.  nums = [3,4,-5,1]
i=1: v=|4|=4 -> idx 3: nums[3]=1 > 0 -> nums[3] = -1.  nums = [3,4,-5,-1]
i=2: v=|-5|=5 -> not in 1..4 -> skip.
i=3: v=|-1|=1 -> idx 0: nums[0]=3 > 0 -> nums[0] = -3.  nums = [-3,4,-5,-1]

scan: i=0: -3 < 0 marked (1 present).  i=1: 4 > 0 UNMARKED -> answer 2 ✓
```

After Pass 2, the sign bits decode the presence set cleanly: index 0 is negative (indicating `1`), index 2 is negative (indicating `3`), and index 3 is negative (indicating `4`). Index 1 remains positive because value `2` never appeared in `nums`. The sentinel value `5` introduced during sanitization falls outside $1 \dots 4$, so it is safely ignored when inspected at `i = 2` even after being negated to `-5`.

## Complexity

**Time.** The algorithm executes three sequential linear scans over `nums`, each performing $O(1)$ work per element:

$$
T(n) = O(n)
$$

**Space.** All presence markers are stored in place within the input array, requiring constant auxiliary memory:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

**Find All Numbers Disappeared in an Array** (`array/hashtable/`) applies the same in-place sign-marking technique and collects every index whose final entry remains positive rather than stopping at the first. **Missing Ranges** (`array/MissingRanges.kt`) and **Set Mismatch** (`array/hashtable/SetMismatch.kt`) explore related missing-value detection problems under different input guarantees.

**Upper-bound proof (interview follow-up).** An interviewer may ask why the answer is guaranteed to be at most $n + 1$. Consider the $n + 1$ integers $\{1, 2, \dots, n + 1\}$. Because the input array holds only $n$ elements, the pigeonhole principle guarantees that at least one integer from $\{1, 2, \dots, n + 1\}$ is absent from `nums`. Any value strictly greater than $n + 1$, as well as any non-positive value, can never be the smallest missing positive integer and therefore cannot affect the presence set over $\{1, \dots, n\}$.
