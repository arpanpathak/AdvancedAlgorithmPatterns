# 11.30 Minimum Number Of Swaps To Make The String Balanced

> **Source**: [`src/main/kotlin/array/greedy/MinimumNumberofSwapstoMaketheStringBalanced.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/greedy/MinimumNumberofSwapstoMaketheStringBalanced.kt)
> **Pattern**: imbalance counting · **Core page**

## The Problem

Given a 0-indexed string `s` of even length `n` containing exactly `n / 2` opening brackets `'['` and `n / 2` closing brackets `']'`, return the **minimum number of swaps** between any two indices `(i, j)` required to make `s` a balanced bracket sequence. A string is **balanced** if it is empty, can be written as `AB` where `A` and `B` are balanced, or can be written as `[A]` where `A` is balanced (equivalently, no prefix contains more `']'` than `'['`).

- Constraints: $2 \le n \le 10^5$; `n` is even; `s` has equal counts of `'['` and `']'`.

## Examples

```
Example 1:
Input:  s = "][]["
Output: 1
Explanation:
  Swap index 0 (']') with index 3 ('[') to obtain "[[]]", which is balanced.
  Since s is initially unbalanced, 1 swap is the minimum.

Example 2:
Input:  s = "]]][[["
Output: 2
Explanation:
  - Swap 1: exchange index 0 (']') and index 5 ('[') -> "[]][[]".
  - Swap 2: exchange index 2 (']') and index 3 ('[') -> "[][][]".
  Peak excess of ']' over '[' is 3, and each swap reduces peak excess by at most 2,
  so ceil(3 / 2) = 2 swaps is both necessary and sufficient.

Example 3:
Input:  s = "[]"
Output: 0
Explanation:
  The string is already balanced, so 0 swaps are needed.
```

<figure>
<img src="../figures/ch11_minimum_number_of_swaps_to_make_the_string_balanced.svg" alt="Minimum Number Of Swaps To Make The String Balanced diagram"/>
</figure>

## Intuition: Peak Imbalance and Pairwise Correction

Consider `s = "]]][[["`. Scanning from left to right and counting how many more closing brackets `']'` than opening brackets `'['` have appeared yields running excesses `1, 2, 3, 2, 1, 0`, peaking at `3` after the third `']'`. Swapping the first `']'` (index 0) with the last `'['` (index 5) turns the string into `"[]][[]"`, resolving two unmatched pairs at once and cutting the peak excess from `3` to `1`. One more swap between index 2 and index 3 produces `"[][][]"`, balancing the string in `2` swaps.

For a bracket string of even length $n$, searching over pairwise swaps via breadth-first search or backtracking explores a state space of size $\binom{n}{n/2}$, which grows exponentially in $n$. Even simulating greedy swaps explicitly with two pointers requires $O(n)$ auxiliary memory for a mutable character buffer, although the minimum swap count depends only on a single scalar invariant.

Scanning `s` from left to right, define `imbalance` at index $i$ as the running excess of closing brackets `']'` over opening brackets `'['`, incrementing on `']'` and decrementing on `'['`. Because `s` contains equal numbers of `'['` and `']'`, the string is balanced if and only if `imbalance <= 0` at every prefix. Let $M = \text{maxImbalance}$ denote the peak prefix excess reached during the scan.

Swapping a closing bracket `']'` at index $p$ with an opening bracket `'['` at a later index $q > p$ changes the prefix contribution at $p$ from $+1$ to $-1$, lowering `imbalance` by exactly $2$ across every prefix index $i \in [p, q - 1]$ and leaving all other prefixes unchanged. Because no swap can reduce $M$ by more than $2$, at least $\lceil M / 2 \rceil$ swaps are necessary; conversely, repeatedly exchanging the leftmost unmatched `']'` with the rightmost unmatched `'['` reduces $M$ by $2$ (or to $0$ when $M = 1$) per swap, achieving the exact bound:

$$
\text{swaps} = \left\lceil \frac{M}{2} \right\rceil = \left\lfloor \frac{M + 1}{2} \right\rfloor.
$$

In the algorithm, this closed form means no swaps are ever simulated: the loop updates `imbalance`, records its maximum in `maxImbalance`, and returns `(maxImbalance + 1) / 2`.

Tracing `s = "]]][[["`:

| Index `i` | `s[i]` | Delta | `imbalance` | `maxImbalance` |
| --- | --- | --- | --- | --- |
| `0` | `']'` | `+1` | `1` | `1` |
| `1` | `']'` | `+1` | `2` | `2` |
| `2` | `']'` | `+1` | `3` | `3` |
| `3` | `'['` | `-1` | `2` | `3` |
| `4` | `'['` | `-1` | `1` | `3` |
| `5` | `'['` | `-1` | `0` | `3` |

With peak excess $M = 3$, the minimum number of swaps is $(3 + 1) / 2 = 2$.

<div class="callout keyidea">
<span class="label">Key idea</span>

A single swap between an unmatched leading `']'` and an unmatched trailing `'['` decreases the prefix excess by $2$ across the intervening span. Consequently, the peak closing-bracket excess $M = \max_i \text{imbalance}(i)$ determines both the lower bound and the constructive upper bound: exactly $\lceil M / 2 \rceil = (M + 1) / 2$ swaps suffice to balance `s`.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Truncating integer division `maxImbalance / 2` undercounts by one swap whenever `maxImbalance` is odd (such as `maxImbalance = 1` for `"][]["` or `maxImbalance = 3` for `"]]][[["`). Computing `(maxImbalance + 1) / 2` evaluates $\lceil \text{maxImbalance} / 2 \rceil$ accurately for all non-negative integers, including `0` (already balanced).

</div>

Tracking `imbalance` and `maxImbalance` takes one linear scan with two scalar variables:

```kotlin
var imbalance = 0
var maxImbalance = 0

for (char in s) {
    if (char == '[') imbalance--
    else imbalance++

    maxImbalance = maxOf(maxImbalance, imbalance)
}
return (maxImbalance + 1) / 2
```

## Approach 1: Imbalance Counting (Optimal)

```kotlin
class MinimumNumberofSwapstoMaketheStringBalanced {
    /**
     * @param s bracket string
     * @return   min swaps
     */
    fun minSwaps(s: String): Int {
        var imbalance = 0
        var maxImbalance = 0

        for (char in s) {
            if (char == '[') imbalance--
            else imbalance++

            maxImbalance = maxOf(maxImbalance, imbalance)
        }
        return (maxImbalance + 1) / 2
    }
}
```

```java
public class MinimumNumberOfSwapsToMakeTheStringBalanced {
    /**
     * @param s bracket string
     * @return   min swaps
     */
    public int minSwaps(String s) {
        int imbalance = 0, maxImbalance = 0;

        for (char c : s.toCharArray()) {
            if (c == '[') imbalance--;
            else imbalance++;

            maxImbalance = Math.max(maxImbalance, imbalance);
        }

        return (maxImbalance + 1) / 2;
    }
}
```

```cpp
#include <string>
#include <algorithm>

class MinimumNumberOfSwapsToMakeTheStringBalanced {
public:
    /**
     * @param s bracket string
     * @return   min swaps
     */
    int minSwaps(std::string s) {
        int imbalance = 0, maxImbalance = 0;

        for (char c : s) {
            if (c == '[') imbalance--;
            else imbalance++;

            maxImbalance = std::max(maxImbalance, imbalance);
        }

        return (maxImbalance + 1) / 2;
    }
};
```

```python
def min_swaps(s: str) -> int:
    """
    @param s: bracket string
    @return:  min swaps
    """
    imbalance = max_imbalance = 0

    for ch in s:
        imbalance += 1 if ch == "]" else -1
        max_imbalance = max(max_imbalance, imbalance)

    return (max_imbalance + 1) // 2
```

```rust
impl Solution {
    /// @param s bracket string
    /// @return  min swaps
    pub fn min_swaps(s: String) -> i32 {
        let (mut imbalance, mut max_imbalance) = (0, 0);

        for b in s.bytes() {
            imbalance += if b == b']' { 1 } else { -1 };
            max_imbalance = max_imbalance.max(imbalance);
        }
        (max_imbalance + 1) / 2
    }
}
```

## Dry Run

**Input:** `s = "]]][[["`.

```
Start: imbalance = 0, maxImbalance = 0
i = 0, ch = ']': imbalance = 0 + 1 = 1 -> maxImbalance = 1
i = 1, ch = ']': imbalance = 1 + 1 = 2 -> maxImbalance = 2
i = 2, ch = ']': imbalance = 2 + 1 = 3 -> maxImbalance = 3
i = 3, ch = '[': imbalance = 3 - 1 = 2 -> maxImbalance = 3
i = 4, ch = '[': imbalance = 2 - 1 = 1 -> maxImbalance = 3
i = 5, ch = '[': imbalance = 1 - 1 = 0 -> maxImbalance = 3

Output: (maxImbalance + 1) / 2 = (3 + 1) / 2 = 2
```

Each swap resolves up to 2 units of peak closing-bracket excess, so a peak imbalance of `3` requires `(3 + 1) / 2 = 2` swaps.

## Complexity

**Time.** For a string of length $n$, the single linear pass performs one constant-time update per character:

$$
T(n) = O(n)
$$

**Space.** Two scalar counters (`imbalance` and `maxImbalance`):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does a single swap reduce the peak imbalance by two?" Exchanging an unmatched leading `']'` with an unmatched trailing `'['` changes the prefix contribution at the earlier position from $+1$ to $-1$, lowering the prefix imbalance by $2$ across the entire span between the two indices.
