# 12.20 Maximum Length Of Concatenated String With Unique Characters

> **Source**: [`src/main/kotlin/string/MaximumLengthofaConcatenatedStringwithUniqueCharacters.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MaximumLengthofaConcatenatedStringwithUniqueCharacters.kt)
> **Pattern**: bitmask backtracking · **Core page**

## The Problem

Given an array of strings `arr` containing only lowercase English letters (`'a'` through `'z'`), form a string `s` by concatenating any subsequence of `arr` (each element of `arr` may be chosen at most once, and the empty subsequence is allowed) such that every character in `s` is unique (no letter appears more than once in `s`). Return the maximum possible length of `s`. If every string in `arr` already contains duplicate internal characters, return `0`.

- Constraints: $1 \le n \le 16$; $1 \le \text{arr}[i].\text{length} \le 26$; each `arr[i]` consists of lowercase English letters.

## Examples

```
Input:  arr = ["un", "iq", "ue"]
Output: 4
Explanation: Valid unique-character concatenations are "" (0), "un" (2), "iq" (2),
             "ue" (2), "uniq" (4), and "ique" (4). Combining "un" and "ue" is invalid
             because 'u' repeats, so the maximum achievable length is 4.
```

```
Input:  arr = ["cha", "r", "act", "ers"]
Output: 6
Explanation: Concatenating "cha" + "ers" produces "chaers" (6 unique letters), and
             "act" + "ers" produces "acters" (6 unique letters). Adding "r" to either
             repeats 'r', and combining "cha" with "act" repeats 'c' and 'a', so the
             maximum length is 6.
```

<figure>
<img src="../figures/ch12_maximum_length_of_concatenated_string.svg" alt="Maximum Length Of Concatenated String diagram"/>
</figure>

## Intuition: Filter Self-Colliding Strings and Backtrack Over Bitmasks

Walk through `arr = ["un", "iq", "ue"]` by encoding each word as a 26-bit integer mask over `'a'..'z'`: `"un"` sets bits `{u, n}`, `"iq"` sets `{i, q}`, and `"ue"` sets `{u, e}`. Starting at `index = 0` with `currentMask = 0` and `currentLength = 0`, including `"un"` yields `{u, n}` (`len = 2`), and including `"iq"` passes `(currentMask and mask) == 0` to reach `{u, n, i, q}` (`len = 4`). At `"ue"`, `(currentMask and mask)` is non-zero because bit `'u'` collides, pruning that branch in a single bitwise instruction; backtracking to skip `"un"` combines `"iq"` and `"ue"` into `{i, q, u, e}` (also `len = 4`).

By contrast, for $n$ input strings, concatenating candidate strings into a mutable `StringBuilder` and testing uniqueness with a `HashSet<Char>` at every recursion node incurs repeated character hashing, string allocation, and set-rollback work across up to $2^{16} = 65{,}536$ branches. Furthermore, retaining input strings that already contain internal duplicate letters (such as `"aa"` or `"aba"`) wastes branches on strings that can never participate in *any* valid concatenation.

The structural invariant that reduces collision testing and state updates to single CPU instructions is **26-bit alphabet bitmasking**, where `currentMask` holds the letters selected so far, `mask` holds the letters of `uniqueStrings[index]`, and `currentLength` tracks the total character count:
1. **Self-collision filtering:** Discard any string with repeated internal characters upfront, because no valid subsequence can include it.
2. **Disjoint-set bit arithmetic:** Map each remaining string to a 26-bit integer `mask` where bit `c - 'a'` is `1` iff character `c` appears in the string. Two character sets are disjoint if and only if `(currentMask and mask) == 0`, and their union is `currentMask or mask`.

In the algorithm, the branch guard `if ((currentMask and mask) == 0)` prunes every character collision in $O(1)$ time, and passing `currentMask or mask` by value into `backtrack(index + 1, ...)` leaves the caller's mask untouched upon return.

<div class="callout keyidea">
<span class="label">Key idea</span>

Encoding character sets as 26-bit integers turns subset collision checks (`(currentMask and mask) == 0`) and state extensions (`currentMask or mask`) into $O(1)$ bitwise operations. Because `currentMask` and `currentLength` are passed by value down the recursion stack, unwinding requires zero explicit undo mutation.

</div>

```kotlin
val uniqueStrings = arr.filter { it.toCharArray().toSet().size == it.length }

fun backtrack(index: Int, currentMask: Int, currentLength: Int) {
    if (index == uniqueStrings.size) {
        maxLen = maxOf(maxLen, currentLength)
        return
    }

    // skip
    backtrack(index + 1, currentMask, currentLength)

    // take (if disjoint)
    val mask = uniqueStrings[index].fold(0) { acc, c -> acc or (1 shl (c - 'a')) }
    if ((currentMask and mask) == 0) {
        backtrack(index + 1, currentMask or mask, currentLength + uniqueStrings[index].length)
    }
}
```

For `arr = ["un", "iq", "ue"]`, the state table below tracks the bitmask subsets (`{u,n}`, `{i,q}`, `{u,e}`) across the include/exclude branches:

| `index` (Word) | `currentMask` Set | `currentLength` | `(currentMask & mask) == 0`? | Exclude Branch | Include Branch |
|----------------|-------------------|-----------------|------------------------------|----------------|----------------|
| `0` (`"un"`) | `{}` | `0` | Yes (`{u,n}`) | `({}, len=0)` | `({u,n}, len=2)` |
| `1` (`"iq"`) | `{u, n}` | `2` | Yes (`{i,q}`) | `({u,n}, len=2)` | `({u,n,i,q}, len=4)` |
| `2` (`"ue"`) | `{u, n, i, q}` | `4` | No (`'u'` collides) | `len = 4` (leaf) | **Pruned** |
| `1` (`"iq"`) | `{}` | `0` | Yes (`{i,q}`) | `({}, len=0)` | `({i,q}, len=2)` |
| `2` (`"ue"`) | `{i, q}` | `2` | Yes (`{u,e}`) | `len = 2` (leaf) | `({i,q,u,e}, len=4)` (leaf) |

<div class="callout warn">
<span class="label">Self-duplicate trap</span>

Computing a word's bitmask with bitwise OR (`mask |= 1 << (c - 'a')`) without checking whether `bit` is already set in `mask` collapses internal duplicates such as `"aa"` into the same bitmask as `"a"`, while still adding `word.length == 2` to `currentLength`. Either pre-filter self-colliding strings (as in the Kotlin listing) or abort when `(m & bit) != 0` (as in the Java, C++, Python, and Rust listings).

</div>

## Approach 1: Bitmask Backtracking (Optimal)

```kotlin
class MaximumLengthofaConcatenatedStringwithUniqueCharacters {
    /**
     * @param arr strings
     * @return    longest unique-char concatenation
     */
    fun maxLength(arr: List<String>): Int {
        var maxLen = 0
        val uniqueStrings = arr.filter { it.toCharArray().toSet().size == it.length }

        fun backtrack(index: Int, currentMask: Int, currentLength: Int) {
            if (index == uniqueStrings.size) {
                if (currentLength > maxLen) maxLen = currentLength
                return
            }

            val word = uniqueStrings[index]
            var mask = 0
            for (ch in word) mask = mask or (1 shl (ch - 'a'))

            backtrack(index + 1, currentMask, currentLength)

            if ((currentMask and mask) == 0) {
                backtrack(index + 1, currentMask or mask, currentLength + word.length)
            }
        }

        backtrack(0, 0, 0)
        return maxLen
    }
}
```

```java
public class MaximumLengthOfConcatenatedString {
    private int best = 0;

    private void backtrack(String[] arr, int index, int mask, int length) {
        if (index == arr.length) {
            best = Math.max(best, length);
            return;
        }

        backtrack(arr, index + 1, mask, length);

        int m = 0;
        boolean ok = true;

        for (char c : arr[index].toCharArray()) {
            int bit = 1 << (c - 'a');
            if ((m & bit) != 0) { ok = false; break; }
            m |= bit;
        }

        if (ok && (mask & m) == 0) {
            backtrack(arr, index + 1, mask | m, length + arr[index].length());
        }
    }

    /**
     * @param arr strings
     * @return    longest unique-char concatenation
     */
    public int maxLength(List<String> arr) {
        best = 0;
        backtrack(arr.toArray(new String[0]), 0, 0, 0);
        return best;
    }
}
```

```cpp
#include <vector>
#include <string>
#include <algorithm>

class MaximumLengthOfConcatenatedString {
    int best = 0;

    void backtrack(std::vector<std::string>& arr, int index, int mask, int length) {
        if (index == (int)arr.size()) {
            best = std::max(best, length);
            return;
        }

        backtrack(arr, index + 1, mask, length);

        int m = 0;
        bool ok = true;

        for (char c : arr[index]) {
            int bit = 1 << (c - 'a');
            if (m & bit) { ok = false; break; }
            m |= bit;
        }

        if (ok && !(mask & m)) {
            backtrack(arr, index + 1, mask | m, length + arr[index].size());
        }
    }

public:
    /**
     * @param arr strings
     * @return    longest unique-char concatenation
     */
    int maxLength(std::vector<std::string>& arr) {
        best = 0;
        backtrack(arr, 0, 0, 0);
        return best;
    }
};
```

```python
def max_length(arr: list[str]) -> int:
    """
    @param arr: strings
    @return:    longest unique-char concatenation
    """
    best = 0

    def backtrack(index: int, mask: int, length: int) -> None:
        nonlocal best
        if index == len(arr):
            best = max(best, length)
            return

        backtrack(index + 1, mask, length)

        m = 0
        ok = True

        for ch in arr[index]:
            bit = 1 << (ord(ch) - ord("a"))
            if m & bit:
                ok = False
                break
            m |= bit

        if ok and (mask & m) == 0:
            backtrack(index + 1, mask | m, length + len(arr[index]))

    backtrack(0, 0, 0)
    return best
```

```rust
impl Solution {
    /// @param arr strings
    /// @return    longest unique-char concatenation
    pub fn max_length(arr: Vec<String>) -> i32 {
        fn backtrack(arr: &[String], index: usize, mask: u32, length: i32, best: &mut i32) {
            if index == arr.len() {
                *best = (*best).max(length);
                return;
            }

            backtrack(arr, index + 1, mask, length, best);

            let mut m = 0u32;

            for b in arr[index].bytes() {
                let bit = 1u32 << (b - b'a');
                if m & bit != 0 {
                    return;
                }
                m |= bit;
            }

            if mask & m == 0 {
                backtrack(arr, index + 1, mask | m, length + arr[index].len() as i32, best);
            }
        }

        let mut best = 0;
        backtrack(&arr, 0, 0, 0, &mut best);
        best
    }
}
```

## Dry Run

**Input:** `arr = ["un", "iq", "ue"]`.

```
skip all: 0.  take "un" (mask u|n, len 2).  + "iq" (disjoint): len 4.  + "ue"? u collides -> skip.
Other branches: "iq"+"ue" = 4.  "un"+"ue" collides.
best = 4 ✓
```

## Complexity

Let $n$ denote the number of strings in `arr`.

**Time.** At most $2^n$ include/exclude branches:

$$
T(n) = O(2^n)
$$

Each of the at most $n$ valid words branches into skip and (when disjoint) take calls, with each collision check and union executing in constant-time bitwise arithmetic (each valid word has length at most 26).

**Space.** Recursion stack depth:

$$
S(n) = O(n)
$$

Because `currentMask` and `currentLength` are passed by value, auxiliary memory consists of the filtered word list and at most $n$ active call frames.

## Variants and Follow-Ups

- **Subsets II** ([12.12](subsets-ii.md)): Shares the same include/exclude backtracking structure.
- **Follow-up question:** Why represent strings as bitmasks? Two strings share no characters if and only if their bitmasks have bitwise AND equal to zero. Once a string's mask is computed, compatibility testing and state updates execute in $O(1)$ time.
