# 11.32 Minimum Deletions To Make String Balanced

> **Source**: [`src/main/kotlin/greedy/MinimumDeletionsToMakeStringBalanced.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/greedy/MinimumDeletionsToMakeStringBalanced.kt)
> **Pattern**: running b-count · **Core page**

## The Problem

Given a string `s` consisting of the characters `'a'` and `'b'`, return the minimum number of character deletions required to make `s` balanced. A string is **balanced** if there is no pair of indices $(i, j)$ with $i < j$ such that `s[i] == 'b'` and `s[j] == 'a'`; equivalently, every `'a'` must precede every `'b'`.

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Example 1:
Input:  s = "aababbab"
Output: 2
Explanation:
  Deleting the 'b' at index 2 and the 'a' at index 6 leaves "aaabbb", which is balanced
  (every 'a' precedes every 'b'). Alternatively, deleting the 'a' characters at indices 3
  and 6 leaves "aabbbb". No single deletion can remove all ('b', 'a') inversions, so 2 is minimum.

Example 2:
Input:  s = "bbaaaaabb"
Output: 2
Explanation:
  Deleting the two leading 'b' characters at indices 0 and 1 yields "aaaaabb", which is
  balanced. Deleting the five 'a' characters instead would cost 5 deletions, so 2 is minimum.
```

<figure>
<img src="../figures/ch11_minimum_deletions_to_make_string_balanced.svg" alt="Minimum Deletions To Make String Balanced diagram"/>
</figure>

## Intuition: Maintaining the Minimum Prefix Cost

Consider `s = "aababbab"`. Reading from left to right, the prefix `"aab"` is already balanced (`"aa"` followed by `"b"`). When the next `'a'` arrives at index 3 to form `"aaba"`, that `'a'` conflicts with the single preceding `'b'`. Restoring balance requires either deleting the new `'a'` (1 deletion) or deleting every preceding `'b'` (also 1 deletion). Later, after `"aababb"`, three `'b'` characters have appeared while the best prefix deletion cost is 1; when the `'a'` at index 6 arrives, deleting that `'a'` raises the cost to `1 + 1 = 2`, which is cheaper than deleting all 3 earlier `'b'` characters.

For a string `s` of length $n$, enumerating all $2^n$ subsequences to locate the longest balanced subsequence takes exponential time. A split-boundary formulation that counts `'b'` characters to the left and `'a'` characters to the right of every cut achieves $O(n)$ time, yet requires either two passes or $O(n)$ auxiliary arrays.

Formally, a string over `{'a', 'b'}` is balanced if and only if it has the form $a^p b^q$ for non-negative integers $p$ (leading `'a'` characters) and $q$ (trailing `'b'` characters). Let `deletions` denote the minimum number of deletions required to balance the prefix processed so far, and let `bCount` record the total number of `'b'` characters seen in that prefix. Appending `'b'` to an already balanced prefix preserves balance at zero additional cost, so only `bCount` increments. Appending `'a'` conflicts with every earlier `'b'`, leaving two exhaustive and mutually exclusive options to restore balance for the extended prefix:

1. Delete the current `'a'`, paying `deletions + 1`.
2. Retain the current `'a'` and delete every preceding `'b'`, paying `bCount`.

Updating `deletions = minOf(deletions + 1, bCount)` chooses the cheaper option at each `'a'`, maintaining the exact prefix optimum in constant space without revisiting earlier characters. Tracing `s = "aababbab"`:

| Step | `ch` | Prior `bCount` | Prior `deletions` | Transition | New `bCount` | New `deletions` |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `'a'` | `0` | `0` | `min(0 + 1, 0)` | `0` | `0` |
| 2 | `'a'` | `0` | `0` | `min(0 + 1, 0)` | `0` | `0` |
| 3 | `'b'` | `0` | `0` | increment `bCount` | `1` | `0` |
| 4 | `'a'` | `1` | `0` | `min(0 + 1, 1)` | `1` | `1` |
| 5 | `'b'` | `1` | `1` | increment `bCount` | `2` | `1` |
| 6 | `'b'` | `2` | `1` | increment `bCount` | `3` | `1` |
| 7 | `'a'` | `3` | `1` | `min(1 + 1, 3)` | `3` | `2` |
| 8 | `'b'` | `3` | `2` | increment `bCount` | `4` | `2` |

<div class="callout keyidea">
<span class="label">Key idea</span>

Every balanced prefix ending at index `i` either deletes `s[i]` or retains it. When `s[i] == 'b'`, retaining it is always free; when `s[i] == 'a'`, retaining it forces the deletion of all `bCount` prior `'b'` characters, whereas deleting it extends the previous optimal prefix by $1$. The recurrence $\text{deletions} \leftarrow \min(\text{deletions} + 1, \text{bCount})$ therefore solves the global problem in one $O(n)$ pass with $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The counter `bCount` must never be decremented or reset when `deletions` updates. Even if earlier steps preferred deleting `'a'` characters, a subsequent burst of `'a'` characters may make deleting *all* original `'b'` characters in the prefix cheaper overall; `bCount` must remain the exact count of `'b'` characters in `s[0..i]`.

</div>

The recurrence reduces to a single loop over `s`:

```kotlin
var deletions = 0
var bCount = 0

for (ch in s) {
    if (ch == 'b') {
        bCount++
    } else {
        deletions = minOf(deletions + 1, bCount)   // delete this a, or delete all b's so far
    }
}
return deletions
```

**Why the recurrence is optimal.** At each `'a'`, any valid balanced prefix either removes this `'a'` (requiring the optimal solution for the preceding prefix plus one deletion) or keeps this `'a'` (forcing all earlier `'b'` characters to be deleted). Because these two cases partition all feasible solutions for the prefix, their minimum is exact.

## Approach 1: Running `b`-Count (Optimal)

```kotlin
class MinimumDeletionsToMakeStringBalanced {
    /**
     * @param s 'a'/'b' string
     * @return  min deletions
     */
    fun minimumDeletions(s: String): Int {
        val n = s.length
        var deletions = 0
        var bCount = 0

        for (ch in s) {
            if (ch == 'b') {
                bCount++
            } else {
                deletions = minOf(deletions + 1, bCount)
            }
        }
        return deletions
    }
}
```

```java
public class MinimumDeletionsToMakeStringBalanced {
    /**
     * @param s 'a'/'b' string
     * @return  min deletions
     */
    public int minimumDeletions(String s) {
        int deletions = 0, bCount = 0;

        for (char c : s.toCharArray()) {
            if (c == 'b') bCount++;
            else deletions = Math.min(deletions + 1, bCount);
        }

        return deletions;
    }
}
```

```cpp
#include <string>
#include <algorithm>

class MinimumDeletionsToMakeStringBalanced {
public:
    /**
     * @param s 'a'/'b' string
     * @return  min deletions
     */
    int minimumDeletions(std::string s) {
        int deletions = 0, bCount = 0;

        for (char c : s) {
            if (c == 'b') bCount++;
            else deletions = std::min(deletions + 1, bCount);
        }

        return deletions;
    }
};
```

```python
def minimum_deletions(s: str) -> int:
    """
    @param s: 'a'/'b' string
    @return:  min deletions
    """
    deletions = 0
    b_count = 0

    for ch in s:
        if ch == "b":
            b_count += 1
        else:
            deletions = min(deletions + 1, b_count)

    return deletions
```

```rust
impl Solution {
    /// @param s 'a'/'b' string
    /// @return  min deletions
    pub fn minimum_deletions(s: String) -> i32 {
        let (mut deletions, mut b_count) = (0, 0);

        for b in s.bytes() {
            if b == b'b' {
                b_count += 1;
            } else {
                deletions = (deletions + 1).min(b_count);
            }
        }

        deletions
    }
}
```

## State Invariants

```kotlin
var deletions = 0
var bCount = 0
for (ch in s) {
    if (ch == 'b') {
        bCount++
    } else {
        deletions = minOf(deletions + 1, bCount)
    }
}
return deletions
```

After deletions, a balanced string has the form `aaa...bbb...`: no `'a'` appears after any `'b'`. During a single left-to-right pass, two integer invariants suffice to characterize the entire prefix:

- **`bCount` records the total number of `'b'` characters in the prefix.** Every earlier `'b'` conflicts with a newly arriving `'a'`, so `bCount` equals the exact cost of clearing all `'b'` characters before the current index.
- **Each `'a'` presents a binary decision.** Removing the current `'a'` costs `deletions + 1`, whereas keeping it requires removing all preceding `'b'` characters at cost `bCount`. The update `minOf(deletions + 1, bCount)` selects the smaller cost for the current prefix.
- **Optimal substructure without extra memory.** This loop is space-optimized dynamic programming: `deletions` stores the minimum deletions to balance `s[0..i]`. Because the transition for index `i` depends solely on `deletions` from `i - 1` and `bCount`, no DP table or backtracking is required.
- **Why counting inversions alone is insufficient.** Knowing the number of `'a'` characters that follow a `'b'` does not determine whether deleting `'a'` characters or `'b'` characters is cheaper; the recurrence resolves that trade-off directly at each prefix.

Tracing `"aababbab"`: `a, a` incur 0 deletions (`bCount = 0`), `b` sets `bCount = 1`, `a` updates `min(1, 1) = 1`, `b, b` advance `bCount` to 3, `a` updates `min(2, 3) = 2`, and the final `b` sets `bCount = 4`, yielding 2.

## Dry Run

**Input:** `s = "aababbab"`.

```
a: 0.  a: 0.  b: b=1.  a: min(1,1)=1.  b: b=2.  b: b=3.  a: min(2,3)=2.  b: b=4.
Output: 2 ✓
```

## Complexity

**Time.** For a string of length $n$, the single linear pass updates two integer counters once per character:

$$
T(n) = O(n)
$$

**Space.** Two scalar counters (`deletions` and `bCount`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does the minimum update compose into a global optimum?" At every `'a'`, any balanced prefix either deletes that `'a'` (extending the optimal solution for the shorter prefix by one) or keeps it (forcing all prior `'b'` characters to be deleted); because both cases are exhaustive, maintaining their minimum preserves optimality across the entire string.
