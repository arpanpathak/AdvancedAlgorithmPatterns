# 11.24 Partition Labels

> **Source**: [`src/main/kotlin/sliding_window/PartitionLabels.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sliding_window/PartitionLabels.kt)
> **Pattern**: last-occurrence partition · **Core page**

## The Problem

Given a string `s`, partition it into as many contiguous parts as possible such that each character appears in at most one part, and return a list of integers representing the lengths of these parts.

- Constraints: $1 \le n \le 500$; lowercase English letters.

## Examples

```
Example 1:
Input:  s = "ababcbacadefegdehijhklij"
Output: [9, 7, 8]
Explanation:
  The string partitions into 3 contiguous substrings:
    "ababcbaca" (length 9, uses only {a, b, c}),
    "defegde"   (length 7, uses only {d, e, f, g}),
    "hijhklij"  (length 8, uses only {h, i, j, k, l}).
  No letter appears in more than one part, and no part can be split further without
  separating two occurrences of the same letter.

Example 2:
Input:  s = "eccbbbbdec"
Output: [10]
Explanation:
  'e' appears at indices 0 and 8, forcing the first part to reach at least index 8.
  Inside that range, 'c' appears at indices 1 and 9, extending the boundary to the end.
  Therefore, the entire string must stay in a single part of length 10.
```

<figure>
<img src="../figures/ch11_partition_labels.svg" alt="Partition Labels diagram"/>
</figure>

## Intuition: A Partition Ends Where Its Characters' Last Occurrences Peak

Consider the first example `s = "ababcbacadefegdehijhklij"`. The very first character `'a'` appears again at index `8`, so the first partition cannot close before index `8`. Scanning through indices `0` to `8` encounters `'b'` (last seen at `5`) and `'c'` (last seen at `7`), neither of which extends past `8`. Once the scan reaches index `8`, every character inside `"ababcbaca"` has made its final appearance in the string, so the first cut closes immediately with length `9`. In contrast, on `s = "eccbbbbdec"`, `'e'` starts at `0` and reappears at `8`, while `'c'` inside that span reappears at `9`, pushing the required boundary all the way to the end for a single partition of length `10`.

For a string of length $n$, testing all $2^{n - 1}$ cut subsets takes exponential time, and even a quadratic greedy scan that checks at each index whether any character in the current prefix reappears in the remaining suffix repeats $O(n)$ membership work per position.

Instead, view each distinct character `c` in `s` as defining an indivisible span $[\text{first}(c), \text{last}(c)]$, where $\text{first}(c)$ and $\text{last}(c)$ are the leftmost and rightmost indices of `c` in `s`. Because `c` may appear in at most one part, its entire span must lie inside a single partition. Precomputing `lastSeenAt[c] = last(c)` turns the partitioning rule into a frontier-closure invariant: let `startIndex` mark the start of the active partition, `i` be the current scan index, and `maxLastIndex` track the farthest last occurrence among all characters seen in `[startIndex, i]`. At each step, the algorithm updates `maxLastIndex = max(maxLastIndex, lastSeenAt[s[i]])`, extending the partition's minimum required right endpoint whenever a character recurs further ahead. At the earliest index where `i == maxLastIndex`, no character in `[startIndex, i]` appears later in `s`, so the algorithm emits the part length `i - startIndex + 1` and advances `startIndex` to `i + 1`. Cutting earlier splits an active character span (invalid), whereas delaying the cut merges two independent valid partitions and strictly reduces the total partition count.

Tracing `s = "abacdc"` with precomputed last occurrences (`a -> 2`, `b -> 1`, `c -> 5`, `d -> 4`):

| Index `i` | `s[i]` | `lastSeenAt[s[i]]` | `maxLastIndex` | `i == maxLastIndex`? | Updated `startIndex` | Emitted length |
| --- | --- | --- | --- | --- | --- | --- |
| `0` | `'a'` | `2` | `2` | No | `0` | none |
| `1` | `'b'` | `1` | `2` | No | `0` | none |
| `2` | `'a'` | `2` | `2` | Yes | `3` | `3` (`"aba"`) |
| `3` | `'c'` | `5` | `5` | No | `3` | none |
| `4` | `'d'` | `4` | `5` | No | `3` | none |
| `5` | `'c'` | `5` | `5` | Yes | `6` | `3` (`"cdc"`) |

<div class="callout keyidea">
<span class="label">Key idea</span>

Each character `c` imposes a right-endpoint requirement `lastSeenAt[c]` on the partition containing it. Maintaining the running frontier `maxLastIndex = max(maxLastIndex, lastSeenAt[s[i]])` closes a partition at the exact earliest index `i == maxLastIndex` where no character inside `[startIndex, i]` recurs later, maximizing the number of valid partitions.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The last-occurrence table `lastSeenAt` must be populated across the entire string before the partition scan begins; updating it on the fly misses future occurrences of characters already inside the current segment. Upon closing a partition at index `i`, `startIndex` must advance to `i + 1` immediately so that the next partition length is computed accurately.

</div>

The frontier-closure scan requires two linear passes over `s`:

```kotlin
val lastSeenAt = mutableMapOf<Char, Int>().apply {
    s.forEachIndexed { index, char -> this[char] = index }
}
var (startIndex, maxLastIndex) = Pair(0, 0)

s.forEachIndexed { index, char ->
    maxLastIndex = maxOf(maxLastIndex, lastSeenAt[char]!!)

    if (index == maxLastIndex) {
        partitionLengths.add(index - startIndex + 1)
        startIndex = index + 1
    }
}
return partitionLengths
```

**Why does the peak condition define a valid boundary?** Any character appearing at a later index forces the current partition to extend at least through its final occurrence; thus `maxLastIndex` is the minimum required right endpoint of the current segment. When the scan index catches up to `maxLastIndex`, no character within `[startIndex, index]` recurs later in `s`, guaranteeing a valid cut.

## Approach 1: Greedy Last-Occurrence Scan (Optimal)

```kotlin
class PartitionLabels {
    /**
     * @param s input string
     * @return  partition lengths
     */
    fun partitionLabels(s: String): List<Int> {
        val partitionLengths = mutableListOf<Int>()
        val lastSeenAt = mutableMapOf<Char, Int>().apply {
            s.forEachIndexed { index, char -> this[char] = index }
        }

        var (startIndex, maxLastIndex) = Pair(0, 0)

        s.forEachIndexed { index, char ->
            maxLastIndex = maxOf(maxLastIndex, lastSeenAt[char]!!)

            if (index == maxLastIndex) {
                partitionLengths.add(index - startIndex + 1)
                startIndex = index + 1
            }
        }
        return partitionLengths
    }
}
```

```java
import java.util.*;

public class PartitionLabels {
    /**
     * @param s input string
     * @return  partition lengths
     */
    public List<Integer> partitionLabels(String s) {
        int[] last = new int[26];

        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;

        List<Integer> result = new ArrayList<>();
        int start = 0, maxLast = 0;

        for (int i = 0; i < s.length(); i++) {
            maxLast = Math.max(maxLast, last[s.charAt(i) - 'a']);

            if (i == maxLast) {
                result.add(i - start + 1);
                start = i + 1;
            }
        }

        return result;
    }
}
```

```cpp
#include <string>
#include <vector>
#include <array>
#include <algorithm>

class PartitionLabels {
public:
    /**
     * @param s input string
     * @return  partition lengths
     */
    std::vector<int> partitionLabels(std::string s) {
        std::array<int, 26> last{};

        for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;

        std::vector<int> result;
        int start = 0, maxLast = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            maxLast = std::max(maxLast, last[s[i] - 'a']);

            if (i == maxLast) {
                result.push_back(i - start + 1);
                start = i + 1;
            }
        }

        return result;
    }
};
```

```python
def partition_labels(s: str) -> list[int]:
    """
    @param s: input string
    @return:  partition lengths
    """
    last = {ch: i for i, ch in enumerate(s)}

    result = []
    start = max_last = 0

    for i, ch in enumerate(s):
        max_last = max(max_last, last[ch])

        if i == max_last:
            result.append(i - start + 1)
            start = i + 1

    return result
```

```rust
impl Solution {
    /// @param s input string
    /// @return  partition lengths
    pub fn partition_labels(s: String) -> Vec<i32> {
        let mut last = [0usize; 26];

        for (i, b) in s.bytes().enumerate() {
            last[(b - b'a') as usize] = i;
        }

        let mut result = Vec::new();
        let (mut start, mut max_last) = (0, 0);

        for (i, b) in s.bytes().enumerate() {
            max_last = max_last.max(last[(b - b'a') as usize]);

            if i == max_last {
                result.push((i - start + 1) as i32);
                start = i + 1;
            }
        }

        result
    }
}
```

## Dry Run

**Input:** `s = "ababcbacadefegdehijhklij"`.

```
last: a=8, b=5, c=7, d=14, e=15, f=11, g=13, h=19, i=22, j=23, k=20, l=21.
scan: a(0): max=8.  b(1): 8.  a(2): 8.  b(3): 8.  c(4): 8.  b(5): 8.  a(6): 8.  c(7): 8.
  a(8): 8 == index -> cut [0,8] len 9.  start=9.
  d(9): max=14.  e(10): 15.  f(11): 15.  g(12): 15.  e(13): 15.  d(14): 15.  e(15): 15 -> cut len 7.
  h(16): 19.  i(17): 22.  j(18): 23.  h(19): 23.  k(20): 23.  l(21): 23.  i(22): 23.  j(23): 23 -> len 8.
Output: [9,7,8]
```

## Complexity

Let $n$ be the length of the input string `s`.

**Time.** One pass populates `lastSeenAt` and a second pass tracks `maxLastIndex` and emits partition lengths:

$$
T(n) = O(n)
$$

**Space.** The last-occurrence table stores at most 26 entries for lowercase English letters (excluding the output list):

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why does this produce the maximum number of partitions?" Every cut is placed at the earliest index where no character in the current part recurs later. Cutting earlier would split a character across two parts (invalid), whereas cutting later would merge two independent parts (reducing the total count). The peak condition is therefore both necessary and sufficient.
