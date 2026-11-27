# 9.8 Find The Index Of The First Occurrence (Rabin-Karp)

> **Source:** [`src/main/kotlin/string/pattern_matching/FindTheIndexofTheFirstOccurrenceIna String_RabinKarp.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/pattern_matching/FindTheIndexofTheFirstOccurrenceIna%20String_RabinKarp.kt)
> **Pattern:** rolling hash · **Core page**

## The Problem

Given two non-empty strings `haystack` (length $n$) and `needle` (length $m$), return the smallest 0-based starting index `i` such that the contiguous substring `haystack[i .. i + m - 1]` equals `needle`. If `needle` does not occur anywhere in `haystack` (including when $m > n$), return `-1`.

- Constraints: $1 \le n, m \le 10^4$; both strings consist of lowercase English letters.

## Examples

```
Input:  haystack = "sadbutsad", needle = "sad"
Output: 0
Explanation: The contiguous substring "sad" appears at index 0 (haystack[0..2]) and index 6 (haystack[6..8]).
             Returning the earliest starting index gives 0.
```

```
Input:  haystack = "leetcode", needle = "leeto"
Output: -1
Explanation: Every length-5 substring of "leetcode" ("leetc", "eetco", "etcod", "tcode") differs from "leeto".
             Because no occurrence exists, return -1.
```

<figure>
<img src="../figures/ch09_find_the_index_of_the_first_occurrence.svg" alt="Find The Index Of The First Occurrence (Rabin-Karp) diagram"/>
</figure>

## Intuition: Comparing Rolling Hashes Instead of Substrings

Consider searching for `needle = "sad"` inside `haystack = "sadbutsad"`. Treating each lowercase letter as a base-26 digit (`a = 0, b = 1, ..., s = 18, ..., z = 25`), the 3-letter pattern `"sad"` corresponds to the single base-26 number $18 \cdot 26^2 + 0 \cdot 26 + 3 = 12171$. When a 3-letter window slides one step from `"sad"` to `"adb"`, recomputing from scratch is unnecessary: subtract the outgoing leading digit ($18 \cdot 26^2$), shift the remaining digits left by multiplying by $26$, and add the incoming digit `'b'` ($1$). Almost every non-matching window fails this $O(1)$ numeric check immediately, and character-by-character verification runs only when a window's numeric fingerprint matches `"sad"`.

Let $n = |\text{haystack}|$ be the length of the text and $m = |\text{needle}|$ be the length of the pattern. A direct sliding-window scan aligns `needle` at each of the $n - m + 1$ candidate start indices and compares up to $m$ characters per window. On repetitive strings such as `haystack = "aaaa...ab"` and `needle = "aaab"`, almost every window fails on its final character, incurring $\Theta(n \cdot m)$ comparisons (up to $10^8$ operations when $n = m = 10^4$).

The **Rabin-Karp** algorithm compresses each length-$m$ substring into a polynomial fingerprint. For any string $s$, window start index $i$, character offset $k \in \{0, \dots, m - 1\}$, zero-based letter value $\text{val}(c) = c - \text{'a'}$, base $B = 26$, and large prime modulus $P = 10^9 + 7$, the hash of the window `s[i..i+m-1]` is:

$$
H(s[i..i+m-1]) = \left(\sum_{k=0}^{m-1} \text{val}(s[i+k]) \cdot B^{m-1-k}\right) \bmod P
$$

In the algorithm, the initialization loop evaluates this sum once to produce `targetHash` for `needle` and the initial `windowHash` for `haystack[0..m-1]`, while precomputing `power = B^{m-1} mod P`. Because consecutive windows `s[i..i+m-1]` and `s[i+1..i+m]` share $m - 1$ overlapping characters, the next fingerprint derives from the previous one in $O(1)$ arithmetic operations: subtract the outgoing leading term $\text{val}(s[i]) \cdot B^{m-1} \bmod P$, multiply the remainder by $B$, and add the incoming character $\text{val}(s[i+m])$. The algorithm invokes the $O(m)$ exact comparison `matches()` only when `windowHash == targetHash`, skipping almost all non-matching alignments in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Precomputing `power = B^(m - 1) mod P` turns every length-$m$ window shift into an $O(1)$ polynomial rolling-hash update, achieving $O(n + m)$ expected time while explicit character verification on hash equality preserves deterministic Las Vegas correctness.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two arithmetic pitfalls corrupt rolling hashes if omitted: first, subtracting `val(c_old) * power % mod` can yield a negative remainder in Kotlin, Java, and C++, so adding `+ mod` before `% mod` is required to keep `windowHash` in $[0, P - 1]$; second, intermediate products `windowHash * base` and `val * power` exceed 32-bit `Int` range when $P = 10^9 + 7$, requiring 64-bit `Long` arithmetic.

</div>

Tracing `haystack = "ababc"`, `needle = "abc"` with $B = 26$ (`a=0, b=1, c=2`), $P = 10^9 + 7$, `power = 26^2 = 676`, and `targetHash = 0 \cdot 676 + 1 \cdot 26 + 2 = 28`:

| Window Range | Substring | Rolling Hash Formula | `windowHash` | Equals `targetHash` (`28`)? | Action |
|---|---|---|---|---|---|
| `[0..2]` | `"aba"` | $0 \cdot 676 + 1 \cdot 26 + 0$ | `26` | No | Slide window |
| `[1..3]` | `"bab"` | $((26 - 0 \cdot 676) \cdot 26 + 1) \bmod P$ | `677` | No | Slide window |
| `[2..4]` | `"abc"` | $((677 - 1 \cdot 676) \cdot 26 + 2) \bmod P$ | `28` | Yes -> `matches()` true | Return `2` |

When deterministic worst-case $O(n + m)$ time is required even against adversarial hash-collision inputs, the KMP automaton in [9.10](find-the-index-of-the-first-occurrence-kmp.md) replaces modular hashing with the LPS fallback table.

## Approach 1: Direct Sliding-Window Comparison ($O(n \cdot m)$)

Comparing each length-$m$ window character by character is straightforward to implement, but degrades to $O(n \cdot m)$ time on repetitive inputs such as `haystack = "aaaa...b"` and `needle = "aaab"`.

## Approach 2: Rolling Hash with Verification (Optimal Expected Time)

```kotlin
class FindTheIndexOfTheFirstOccurrenceInString_RabinKarp {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    fun strStr(haystack: String, needle: String): Int {
        if (needle.isEmpty()) return 0
        if (haystack.length < needle.length) return -1

        val base = 26
        val mod = 1_000_000_007
        val m = needle.length
        var targetHash = 0L
        var windowHash = 0L
        var power = 1L

        // Precompute needle hash and initial window hash
        for (i in 0 until m) {
            targetHash = (targetHash * base + charValue(needle[i])) % mod
            windowHash = (windowHash * base + charValue(haystack[i])) % mod
            if (i < m - 1) power = (power * base) % mod
        }

        // Early check for a match at index 0
        if (windowHash == targetHash && matches(haystack, needle, 0)) {
            return 0
        }

        // Slide the window and update the hash in O(1)
        for (i in m until haystack.length) {
            // Remove the leftmost character and add the new one
            windowHash = (windowHash - charValue(haystack[i - m]) * power % mod + mod) % mod
            windowHash = (windowHash * base + charValue(haystack[i])) % mod

            val startIndex = i - m + 1
            if (windowHash == targetHash && matches(haystack, needle, startIndex)) {
                return startIndex
            }
        }
        return -1
    }

    private fun charValue(c: Char): Int = c - 'a'

    private fun matches(haystack: String, needle: String, start: Int): Boolean {
        for (j in needle.indices) {
            if (haystack[start + j] != needle[j]) return false
        }
        return true
    }
}
```

```java
public class FindTheIndexOfTheFirstOccurrence {
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    public int strStr(String haystack, String needle) {
        if (needle.isEmpty()) return 0;
        if (haystack.length() < needle.length()) return -1;

        int base = 26;
        long mod = 1_000_000_007L;
        int m = needle.length();
        long target = 0, window = 0, power = 1;

        for (int i = 0; i < m; i++) {
            target = (target * base + charValue(needle.charAt(i))) % mod;
            window = (window * base + charValue(haystack.charAt(i))) % mod;
            if (i < m - 1) power = power * base % mod;
        }

        if (window == target && matches(haystack, needle, 0)) return 0;

        for (int i = m; i < haystack.length(); i++) {
            window = (window - charValue(haystack.charAt(i - m)) * power % mod + mod) % mod;
            window = (window * base + charValue(haystack.charAt(i))) % mod;

            int start = i - m + 1;
            if (window == target && matches(haystack, needle, start)) return start;
        }

        return -1;
    }

    private int charValue(char c) { return c - 'a'; }

    private boolean matches(String haystack, String needle, int start) {
        for (int j = 0; j < needle.length(); j++) {
            if (haystack.charAt(start + j) != needle.charAt(j)) return false;
        }

        return true;
    }
}
```

```cpp
#include <string>

class FindTheIndexOfTheFirstOccurrence {
    int charValue(char c) { return c - 'a'; }

    bool matches(const std::string& haystack, const std::string& needle, int start) {
        for (int j = 0; j < (int)needle.size(); j++) {
            if (haystack[start + j] != needle[j]) return false;
        }

        return true;
    }

public:
    /**
     * @param haystack the string to search in
     * @param needle   the pattern to find
     * @return         first index of needle in haystack, or -1
     */
    int strStr(std::string haystack, std::string needle) {
        if (needle.empty()) return 0;
        if (haystack.size() < needle.size()) return -1;

        const long long base = 26, mod = 1'000'000'007LL;
        int m = needle.size();
        long long target = 0, window = 0, power = 1;

        for (int i = 0; i < m; i++) {
            target = (target * base + charValue(needle[i])) % mod;
            window = (window * base + charValue(haystack[i])) % mod;
            if (i < m - 1) power = power * base % mod;
        }

        if (window == target && matches(haystack, needle, 0)) return 0;

        for (int i = m; i < (int)haystack.size(); i++) {
            window = (window - charValue(haystack[i - m]) * power % mod + mod) % mod;
            window = (window * base + charValue(haystack[i])) % mod;

            int start = i - m + 1;
            if (window == target && matches(haystack, needle, start)) return start;
        }

        return -1;
    }
};
```

```python
def str_str(haystack: str, needle: str) -> int:
    """
    @param haystack: the string to search in
    @param needle:   the pattern to find
    @return:         first index of needle in haystack, or -1
    """
    if not needle:
        return 0
    if len(haystack) < len(needle):
        return -1

    base, mod = 26, 1_000_000_007
    m = len(needle)

    target = 0
    window = 0
    power = 1

    for i in range(m):
        target = (target * base + ord(needle[i]) - ord("a")) % mod
        window = (window * base + ord(haystack[i]) - ord("a")) % mod
        if i < m - 1:
            power = power * base % mod

    def matches(start: int) -> bool:
        return haystack[start:start + m] == needle     # confirm (collision guard)

    if window == target and matches(0):
        return 0

    for i in range(m, len(haystack)):
        window = (window - (ord(haystack[i - m]) - ord("a")) * power % mod + mod) % mod
        window = (window * base + ord(haystack[i]) - ord("a")) % mod

        start = i - m + 1
        if window == target and matches(start):
            return start

    return -1
```

```rust
impl Solution {
    /// @param haystack the string to search in
    /// @param needle   the pattern to find
    /// @return         first index of needle in haystack, or -1
    pub fn str_str(haystack: String, needle: String) -> i32 {
        let (h, n) = (haystack.as_bytes(), needle.as_bytes());
        if n.is_empty() {
            return 0;
        }
        if h.len() < n.len() {
            return -1;
        }

        const BASE: i64 = 26;
        const MOD: i64 = 1_000_000_007;
        let m = n.len();
        let (mut target, mut window, mut power) = (0i64, 0i64, 1i64);

        for i in 0..m {
            target = (target * BASE + (n[i] - b'a') as i64) % MOD;
            window = (window * BASE + (h[i] - b'a') as i64) % MOD;
            if i < m - 1 {
                power = power * BASE % MOD;
            }
        }

        if window == target && &h[..m] == n {
            return 0;
        }

        for i in m..h.len() {
            let outgoing = (h[i - m] - b'a') as i64;
            let incoming = (h[i] - b'a') as i64;
            window = (window - outgoing * power % MOD + MOD) % MOD;
            window = (window * BASE + incoming) % MOD;

            let start = i - m + 1;
            if window == target && &h[start..start + m] == n {
                return start as i32;
            }
        }
        -1
    }
}
```

## Dry Run

**Input:** `haystack = "sadbutsad"`, `needle = "sad"` (`s=18, a=0, d=3`, base 26).

```
target hash = ((18)*26 + 0)*26 + 3 = 468*26 + 3 = 12171
window hash at index 0 ("sad") = 12171.  window == target && matches("sad" == "sad") -> return 0 ✓

Input: haystack = "leetcode", needle = "leeto":
  target = hash("leeto"); every window hash differs -> loop exhausts -> -1 ✓
```

Conceptually, advancing the window from `"sad"` to `"adb"` subtracts $s \cdot 26^2$, multiplies by $26$, and adds $b$: three $O(1)$ modular operations replacing an $O(m)$ substring comparison. Invoking `matches()` on hash equality ensures that occasional collisions cannot produce false positives.

## Complexity

Let $n = |\text{haystack}|$ and $m = |\text{needle}|$.

**Time.** Initializing both hashes takes $O(m)$ time, and sliding the window across the remaining $n - m$ positions performs $O(1)$ modular arithmetic per step with rare $O(m)$ collision checks:

$$
T(n, m) = O(n + m) \text{ expected}, \quad O(n \cdot m) \text{ worst case (collisions)}
$$

In practice, only hash-matching windows trigger `matches()`, so expected runtime stays linear in $n + m$, while pathological inputs that collide at every alignment degrade to $O(n \cdot m)$.

**Space.** Only scalar accumulators (`targetHash`, `windowHash`, `power`, and loop indices) are allocated:

$$
S(n, m) = O(1)
$$

## Variants and Follow-Ups

- **Direct and KMP versions** (`string/pattern_matching/` and [9.10](find-the-index-of-the-first-occurrence-kmp.md)): direct comparison provides a baseline without preprocessing, KMP guarantees deterministic linear time, and Rabin-Karp offers $O(1)$ auxiliary space with rolling hashes.
- **Repeated DNA Sequences and rolling-hash problems**: the same sliding polynomial hash detects repeated fixed-length substrings in linear expected time.
- **Analysis question:** *Why is the confirmation pass necessary?* Two distinct strings can share the same base-26 residue modulo $P$. Without `matches()`, a hash collision would return an incorrect index. With verification, the hash serves as a fast filter while direct comparison guarantees exactness.
