# 9.38 Unique Substring With Equal Digit Frequency

> **Source:** [`src/main/kotlin/string/hashtable/UniqueSubstringWithEqualDigitFrequency.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/hashtable/UniqueSubstringWithEqualDigitFrequency.kt)
> **Pattern:** Prefix-frequency substring check · **Core page**

## The Problem

Given a string `s` consisting of decimal digits, count the number of distinct non-empty substrings in which every digit that appears occurs the same number of times.

- Constraints: $1 \le n \le 1000$.

## Examples

```
Input:  s = "1210"   -> Output: 7
        Distinct balanced substrings: "1", "2", "0", "12", "21", "10", "210"
```

<figure>
<img src="../figures/ch09_unique_substring_with_equal_digit_frequency.svg" alt="Unique Substring With Equal Digit Frequency diagram"/>
</figure>

## Intuition: Constant-Time Digit Counts via Prefix Arrays

A naive brute-force baseline enumerates all $\binom{n + 1}{2} = \Theta(n^2)$ substrings `s[start..end]` and rescans each substring from scratch to build its digit frequency table. Recomputing counts from scratch for every pair `(start, end)` performs $\sum_{i=0}^{n-1} \sum_{j=i}^{n-1} (j - i + 1) = \Theta(n^3)$ character-counting operations before accounting for substring hashing, repeating work across overlapping ranges.

Because the alphabet is restricted to the $10$ decimal digits, a prefix-frequency table `prefixFreq[i][d]` storing the count of digit `d` in `s[0..i)` satisfies the additive range invariant:

$$
\text{count}(s[\text{start}..\text{end}], d) = \text{prefixFreq}[\text{end} + 1][d] - \text{prefixFreq}[\text{start}][d] \quad \forall d \in \{0, \dots, 9\}.
$$

This subtraction answers any substring frequency query in $O(10) = O(1)$ time, decoupling balance verification from substring length. A substring is valid if all nonzero counts in its 10-element frequency vector are equal. Inserting valid substrings into a hash set deduplicates repeated occurrences.

```kotlin
val prefixFreq = Array(n + 1) { IntArray(10) }
for (i in 1..n) {
    for (d in 0..9) {
        prefixFreq[i][d] = prefixFreq[i - 1][d]
    }
    prefixFreq[i][s[i - 1] - '0']++
}

val uniqueSubstrings = mutableSetOf<String>()

for (start in 0 until n) {
    for (end in start until n) {
        val counts = IntArray(10)
        for (d in 0..9) counts[d] = prefixFreq[end + 1][d] - prefixFreq[start][d]

        val nonzero = counts.filter { it > 0 }
        if (nonzero.isNotEmpty() && nonzero.all { it == nonzero.first() }) {
            uniqueSubstrings.add(s.substring(start, end + 1))
        }
    }
}
return uniqueSubstrings.size
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Precomputing `prefixFreq[i][d]` for $d \in \{0, \dots, 9\}$ turns every substring frequency query into $10$ constant-time subtractions (`prefixFreq[end + 1][d] - prefixFreq[start][d]`). Checking whether all positive entries in the resulting 10-element vector are equal verifies substring balance in $O(1)$ time per `(start, end)` pair.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two edge conditions require explicit care. First, digits with frequency `0` inside `s[start..end]` must be ignored during the equality check, because only digits present in the substring are required to share the same count. Second, distinct index pairs `(start, end)` can yield identical strings (such as `"1"` at `(0, 0)` and `(2, 2)` in `"1210"`), so deduplication via a hash set (or a Trie) is mandatory to avoid overcounting.

</div>

Tracing `s = "1210"` shows how prefix subtraction evaluates every substring and how the hash set filters duplicates:

| `(start, end)` | Substring | Nonzero counts (`prefix[end+1] - prefix[start]`) | Balanced | Set update |
| :--- | :--- | :--- | :--- | :--- |
| `(0, 0)` | `"1"` | `{1: 1}` | Yes | Insert `"1"` (size 1) |
| `(0, 1)` | `"12"` | `{1: 1, 2: 1}` | Yes | Insert `"12"` (size 2) |
| `(0, 2)` | `"121"` | `{1: 2, 2: 1}` | No | Skip |
| `(0, 3)` | `"1210"` | `{0: 1, 1: 2, 2: 1}` | No | Skip |
| `(1, 1)` | `"2"` | `{2: 1}` | Yes | Insert `"2"` (size 3) |
| `(1, 2)` | `"21"` | `{1: 1, 2: 1}` | Yes | Insert `"21"` (size 4) |
| `(1, 3)` | `"210"` | `{0: 1, 1: 1, 2: 1}` | Yes | Insert `"210"` (size 5) |
| `(2, 2)` | `"1"` | `{1: 1}` | Yes | Duplicate `"1"` (size 5) |
| `(2, 3)` | `"10"` | `{0: 1, 1: 1}` | Yes | Insert `"10"` (size 6) |
| `(3, 3)` | `"0"` | `{0: 1}` | Yes | Insert `"0"` (size 7) |

## Approach 1: Prefix-Frequency Enumeration

```kotlin
class UniqueSubstringWithEqualDigitFrequency {
    /**
     * @param s digit string
     * @return  count of distinct balanced substrings
     */
    fun equalDigitFrequency(s: String): Int {
        val n = s.length
        val uniqueSubstrings = mutableSetOf<String>()

        val prefixFreq = Array(n + 1) { IntArray(10) }
        for (i in 1..n) {
            for (d in 0..9) {
                prefixFreq[i][d] = prefixFreq[i - 1][d]
            }
            prefixFreq[i][s[i - 1] - '0']++
        }

        for (start in 0 until n) {
            for (end in start until n) {
                val counts = IntArray(10)
                for (d in 0..9) {
                    counts[d] = prefixFreq[end + 1][d] - prefixFreq[start][d]
                }

                val nonzero = counts.filter { it > 0 }
                if (nonzero.isNotEmpty() && nonzero.all { it == nonzero.first() }) {
                    uniqueSubstrings.add(s.substring(start, end + 1))
                }
            }
        }
        return uniqueSubstrings.size
    }
}
```

```java
public class UniqueSubstringWithEqualDigitFrequency {
    /**
     * @param s digit string
     * @return  count of distinct balanced substrings
     */
    public int equalDigitFrequency(String s) {
        int n = s.length();
        int[][] prefix = new int[n + 1][10];

        for (int i = 1; i <= n; i++) {
            System.arraycopy(prefix[i - 1], 0, prefix[i], 0, 10);
            prefix[i][s.charAt(i - 1) - '0']++;
        }

        Set<String> result = new HashSet<>();
        for (int start = 0; start < n; start++) {
            for (int end = start; end < n; end++) {
                int[] counts = new int[10];
                for (int d = 0; d < 10; d++) {
                    counts[d] = prefix[end + 1][d] - prefix[start][d];
                }

                int freq = -1;
                boolean ok = true;
                for (int count : counts) {
                    if (count > 0) {
                        if (freq == -1) freq = count;
                        else if (freq != count) { ok = false; break; }
                    }
                }
                if (ok && freq != -1) result.add(s.substring(start, end + 1));
            }
        }
        return result.size();
    }
}
```

```cpp
#include <string>
#include <unordered_set>

class UniqueSubstringWithEqualDigitFrequency {
public:
    /**
     * @param s digit string
     * @return  count of distinct balanced substrings
     */
    int equalDigitFrequency(std::string s) {
        int n = s.size();
        int prefix[n + 1][10] = {};

        for (int i = 1; i <= n; i++) {
            for (int d = 0; d < 10; d++) prefix[i][d] = prefix[i - 1][d];
            prefix[i][s[i - 1] - '0']++;
        }

        std::unordered_set<std::string> result;
        for (int start = 0; start < n; start++) {
            for (int end = start; end < n; end++) {
                int counts[10] = {};
                for (int d = 0; d < 10; d++) {
                    counts[d] = prefix[end + 1][d] - prefix[start][d];
                }

                int freq = -1;
                bool ok = true;
                for (int count : counts) {
                    if (count > 0) {
                        if (freq == -1) freq = count;
                        else if (freq != count) { ok = false; break; }
                    }
                }
                if (ok && freq != -1) result.insert(s.substr(start, end - start + 1));
            }
        }
        return result.size();
    }
};
```

```python
def equal_digit_frequency(s: str) -> int:
    """
    @param s: digit string
    @return:  count of distinct balanced substrings
    """
    n = len(s)
    prefix = [[0] * 10 for _ in range(n + 1)]

    for i in range(1, n + 1):
        prefix[i] = prefix[i - 1][:]
        prefix[i][int(s[i - 1])] += 1

    result = set()
    for start in range(n):
        for end in range(start, n):
            counts = [prefix[end + 1][d] - prefix[start][d] for d in range(10)]
            nonzero = [c for c in counts if c > 0]

            if nonzero and len(set(nonzero)) == 1:
                result.add(s[start:end + 1])

    return len(result)
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param s digit string
    /// @return  count of distinct balanced substrings
    pub fn equal_digit_frequency(s: String) -> i32 {
        let bytes = s.as_bytes();
        let n = bytes.len();
        let mut prefix = vec![[0usize; 10]; n + 1];

        for i in 0..n {
            prefix[i + 1] = prefix[i];
            prefix[i + 1][(bytes[i] - b'0') as usize] += 1;
        }

        let mut unique: HashSet<&str> = HashSet::new();
        for start in 0..n {
            for end in start..n {
                let mut target = None;
                let balanced = (0..10).all(|d| {
                    let count = prefix[end + 1][d] - prefix[start][d];
                    count == 0 || *target.get_or_insert(count) == count
                });
                if balanced && target.is_some() {
                    unique.insert(&s[start..=end]);
                }
            }
        }
        unique.len() as i32
    }
}
```

## Dry Run

**Input:** `s = "1210"`.

```
Substrings evaluated:
  "1"    -> {1:1}             valid
  "12"   -> {1:1, 2:1}        valid
  "121"  -> {1:2, 2:1}        invalid
  "1210" -> {1:2, 2:1, 0:1}   invalid
  "2"    -> {2:1}             valid
  "21"   -> {2:1, 1:1}        valid
  "210"  -> {2:1, 1:1, 0:1}   valid
  "1"    -> {1:1}             duplicate
  "10"   -> {1:1, 0:1}        valid
  "0"    -> {0:1}             valid

Distinct balanced substrings: {"1", "2", "0", "12", "21", "10", "210"} -> count = 7.
```

## Complexity

**Time.** There are $O(n^2)$ substrings, and hashing each valid substring slice takes up to $O(n)$ time (with $O(10)$ digit checks per pair):

$$
T(n) = O(n^3)
$$

**Space.** The prefix table uses $O(n)$ space, and the set of distinct substrings uses up to $O(n^2)$ references (or $O(n^3)$ if copied as owned strings):

$$
S(n) = O(n^2)
$$

## Variants and Follow-Ups

- **Rolling-hash or Trie optimization:** Replacing `substring` hashing with a polynomial rolling hash or a 10-way Trie eliminates the $O(n)$ per-substring hashing cost, reducing time complexity to $O(n^2)$ while preserving $O(n^2)$ space.
- **Role of prefix arrays:** Prefix subtraction retrieves all 10 digit counts for any `[start, end]` range in constant time, keeping the $O(n^2)$ enumeration straightforward for $n \le 1000$.
