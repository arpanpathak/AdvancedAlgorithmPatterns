# 9.33 Shortest Way To Form String

> **Source**: [`src/main/kotlin/string/greedy/ShortestWayToFormAString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/greedy/ShortestWayToFormAString.kt)
> **Pattern**: greedy subsequence scan · **Core page**

## The Problem

Given two strings `source` and `target`, return the minimum number of subsequences of `source` whose concatenation forms `target`. If `target` cannot be formed from subsequences of `source`, return `-1`.

- Constraints: $|source|, |target| \le 1000$.

## Examples

```
Input:  source = "abc", target = "abcbc"
Output: 2
Explanation: "abcbc" can be partitioned into "abc" + "bc".
             Both "abc" (indices [0,1,2]) and "bc" (indices [1,2]) are subsequences of source = "abc".
             One subsequence of length at most 3 cannot form a length-5 string, so the minimum count is 2.
```

```
Input:  source = "abc", target = "acdbc"
Output: -1
Explanation: Character 'd' in target does not appear anywhere in source = "abc".
             Therefore target cannot be constructed from any concatenation of subsequences of source.
```

<figure>
<img src="../figures/ch09_shortest_way_to_form_string.svg" alt="Shortest Way To Form String diagram"/>
</figure>

## Intuition: Greedy Subsequence Consumption Across Repeated Scans

Picture `source = "abc"` as a reusable strip of letters that must be read from left to right, skipping any letters not needed on the current pass. To build `target = "abcbc"`, the first scan over `"abc"` matches `'a'`, `'b'`, and `'c'` in order, consuming the prefix `"abc"` and leaving `"bc"`. The second scan starts again at the beginning of `"abc"`, skips `'a'`, and matches `'b'` and `'c'`, completing `"abcbc"` in `2` passes. By contrast, for `target = "acdbc"`, the character `'d'` never appears in `"abc"`, so no number of passes can form `target` and the answer is `-1`.

### Why Partition Search and Dynamic Programming Are Excessive

Let $n = |\text{source}|$ and $m = |\text{target}|$. A brute-force baseline enumerates all ways to split `target` into contiguous substrings and tests whether each piece is a subsequence of `source`, exploring up to $O(2^m)$ partitions. Dynamic programming over prefixes of `target` avoids exponential blowup by checking, for each prefix length $i \in \{1, \dots, m\}$, all earlier split points $j < i$ such that `target[j..i)` is a subsequence of `source`. That formulation still costs $O(m^2 \cdot n)$ time, performing redundant subsequence checks because stopping a pass early can never help later passes when the remaining suffix could have been shortened further on the current scan.

### Greedy Stays-Ahead Invariant

First verify that every character appearing in `target` exists in `source`; otherwise no concatenation of subsequences can produce `target`. When every character of `target` is present in `source`, a single left-to-right scan of `source` greedily matches the longest possible prefix of the remaining suffix `target[targetIndex..]`.

To prove optimality by an exchange argument, let $k^{\star}$ denote the minimum number of passes used by an optimal decomposition, let $r \ge 0$ count the number of passes completed so far, let $p_r^{\star}$ denote the number of `target` characters covered after $r$ passes of the optimal decomposition, and let $p_r^{\text{greedy}}$ denote the number covered after $r$ passes of the greedy scan. By induction on $r$,

$$
p_r^{\text{greedy}} \ge p_r^{\star}
$$

holds for every $r \ge 0$. In the base case $r = 0$, both start at $0$. If $p_{r-1}^{\text{greedy}} \ge p_{r-1}^{\star}$, then the portion of the optimal $r$-th subsequence lying at or after index $p_{r-1}^{\text{greedy}}$ is itself a valid subsequence of `source`, so the greedy $r$-th scan matches at least as far as $p_r^{\star}$. In the algorithm, this invariant means the inner loop always increments `targetIndex` on every match `source[sourceIndex] == target[targetIndex]` and never holds back a character for a later pass, guaranteeing that the outer loop reaches `target.length` in at most $k^{\star}$ passes.

<div class="callout keyidea">
<span class="label">Key idea</span>

Consuming the longest possible prefix of the remaining `target` suffix during each left-to-right pass over `source` satisfies a greedy stays-ahead invariant, reducing the time complexity from $O(m^2 \cdot n)$ dynamic programming to $O(m \cdot n)$.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Upfront character-set validation (or verifying that `targetIndex` strictly increases during every pass) is mandatory. If `target` contains any character absent from `source`, the inner scan finishes without advancing `targetIndex`, trapping `while (targetIndex < target.length)` in an infinite loop unless `-1` is returned.

</div>

### Step-by-Step State Progression

Tracing `source = "abc"` and `target = "abcbc"` (character set `{'a', 'b', 'c'}` passes validation):

| Pass (`count`) | `sourceIndex` | `source[sourceIndex]` | `targetIndex` | `target[targetIndex]` | Match? | `targetIndex` (after) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `0` | `'a'` | `0` | `'a'` | yes | `1` |
| `1` | `1` | `'b'` | `1` | `'b'` | yes | `2` |
| `1` | `2` | `'c'` | `2` | `'c'` | yes | `3` |
| `2` | `0` | `'a'` | `3` | `'b'` | no | `3` |
| `2` | `1` | `'b'` | `3` | `'b'` | yes | `4` |
| `2` | `2` | `'c'` | `4` | `'c'` | yes | `5` (done) |

The outer loop terminates with `targetIndex == 5` and returns `count = 2`.

```kotlin
val sourceSet = source.toSet()
target.forEach {
    if (!sourceSet.contains(it)) return -1
}

var count = 0
var targetIndex = 0

while (targetIndex < target.length) {
    count++
    var sourceIndex = 0

    while (targetIndex < target.length && sourceIndex < source.length) {
        if (source[sourceIndex] == target[targetIndex]) {
            targetIndex++
        }
        sourceIndex++
    }
}
return count
```

## Approach 1: Greedy Repeated Scans (Optimal)

```kotlin
class ShortestWayToFormAString {
    /**
     * @param source source string
     * @param target target string
     * @return       min subsequence copies or -1
     */
    fun shortestWay(source: String, target: String): Int {
        val sourceSet = source.toSet()

        target.forEach {
            if (!sourceSet.contains(it)) return -1
        }

        var count = 0
        var targetIndex = 0

        while (targetIndex < target.length) {
            count++
            var sourceIndex = 0

            while (targetIndex < target.length && sourceIndex < source.length) {
                if (source[sourceIndex] == target[targetIndex]) {
                    targetIndex++
                }
                sourceIndex++
            }
        }
        return count
    }
}
```

```java
public class ShortestWayToFormString {
    /**
     * @param source source string
     * @param target target string
     * @return       min subsequence copies or -1
     */
    public int shortestWay(String source, String target) {
        boolean[] present = new boolean[26];

        for (char c : source.toCharArray()) present[c - 'a'] = true;

        for (char c : target.toCharArray()) {
            if (!present[c - 'a']) return -1;
        }

        int count = 0, ti = 0;

        while (ti < target.length()) {
            count++;
            int si = 0;

            while (ti < target.length() && si < source.length()) {
                if (source.charAt(si) == target.charAt(ti)) ti++;
                si++;
            }
        }

        return count;
    }
}
```

```cpp
#include <string>
#include <unordered_set>

class ShortestWayToFormString {
public:
    /**
     * @param source source string
     * @param target target string
     * @return       min subsequence copies or -1
     */
    int shortestWay(std::string source, std::string target) {
        std::unordered_set<char> chars(source.begin(), source.end());

        for (char c : target) {
            if (!chars.count(c)) return -1;
        }

        int count = 0, ti = 0;

        while (ti < (int)target.size()) {
            count++;
            int si = 0;

            while (ti < (int)target.size() && si < (int)source.size()) {
                if (source[si] == target[ti]) ti++;
                si++;
            }
        }

        return count;
    }
};
```

```python
def shortest_way(source: str, target: str) -> int:
    """
    @param source: source string
    @param target: target string
    @return:       min subsequence copies or -1
    """
    if not set(target).issubset(set(source)):
        return -1

    count = 0
    ti = 0

    while ti < len(target):
        count += 1
        si = 0

        while ti < len(target) and si < len(source):
            if source[si] == target[ti]:
                ti += 1
            si += 1

    return count
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param source source string
    /// @param target target string
    /// @return       min subsequence copies or -1
    pub fn shortest_way(source: String, target: String) -> i32 {
        let s: Vec<char> = source.chars().collect();
        let t: Vec<char> = target.chars().collect();
        let chars: HashSet<char> = s.iter().map(|&x| x).collect();

        if t.iter().any(|c| !chars.contains(c)) {
            return -1;
        }

        let mut count = 0;
        let mut ti = 0;

        while ti < t.len() {
            count += 1;
            let mut si = 0;

            while ti < t.len() && si < s.len() {
                if s[si] == t[ti] {
                    ti += 1;
                }
                si += 1;
            }
        }

        count
    }
}
```

## Dry Run

**Input:** `source = "abc", target = "abcbc"`.

```
copy 1: scan abc: a(0)✓ b(1)✓ c(2)✓ -> target index 3.
copy 2: scan abc: a(skip), b(3)✓, c(4)✓ -> target index 5.
Output: 2 ✓
```

## Complexity

Let $n = |\text{source}|$ and $m = |\text{target}|$.

**Time.** Once character membership is verified, each pass advances `targetIndex` by at least `1`, so at most $m$ passes are required and each pass scans at most $n$ characters of `source`:

$$
T(n, m) = O(m \cdot n)
$$

The initial membership check adds $O(n + m)$ time, which is absorbed by $O(m \cdot n)$.

**Space.** Storing the character membership set for `source` takes space proportional to the number of distinct characters in `source` (bounded by $n$, or $O(1)$ for a fixed 26-letter alphabet):

$$
S(n) = O(n)
$$

The scan pointers `sourceIndex`, `targetIndex`, and `count` use $O(1)$ extra space.

## Variants and Follow-Ups

- **Is Subsequence** ([9.20](is-subsequence.md)): the single-pass special case checking whether one copy suffices.
- **Interview follow-up:** *Why is the greedy strategy optimal?* Each pass matches the longest possible prefix of the remaining target suffix. By a standard exchange argument, no valid decomposition can advance further in $k$ copies than the greedy decomposition, so the greedy strategy minimizes the total number of copies.
