# Maximum Value of a String in an Array

> **Source:** [`src/main/kotlin/string/MaximumValueOfAStringIsAnArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/MaximumValueOfAStringIsAnArray.kt)
> **Pattern:** linear scan with conditional base-10 parsing · **Core page**

## The Problem

Given an array `strs` of alphanumeric strings, the **value** of each string `s` is defined as follows:

- If `s` consists exclusively of ASCII digits (`'0'` through `'9'`), its value is its base-10 numeric representation (leading zeros ignored).
- Otherwise (if `s` contains at least one lowercase English letter), its value is its character length $|s|$.

Return the **maximum value** across all strings in `strs`.

- Constraints: $1 \le |\text{strs}| \le 100$; $1 \le |\text{strs}[i]| \le 9$; each string contains only lowercase English letters and digits `'0'`–`'9'`.

## Examples

```
Input:  strs = ["alic3", "bob", "3", "4", "00000"]
Output: 5
Explanation:
  "alic3" -> contains letters -> length 5
  "bob"   -> contains letters -> length 3
  "3"     -> digits only      -> value 3
  "4"     -> digits only      -> value 4
  "00000" -> digits only      -> value 0
  Maximum is 5.
```

```
Input:  strs = ["1", "01", "001", "0001"]
Output: 1
Explanation: Every string consists solely of digits and evaluates to 1.
```

<figure>
<img src="../figures/ch09_maximum_value_of_a_string_in_an_array.svg" alt="Maximum Value of a String in an Array diagram"/>
</figure>

## Intuition: Single-Pass Classification and Accumulation

Trace `strs = ["alic3", "bob", "3", "4", "00000"]`. For `"alic3"`, scanning left to right hits `'a'`, which is outside `'0'..'9'`, so the string immediately evaluates to its length `5`. For `"bob"`, the first character `'b'` is non-numeric, giving length `3`. For `"3"` and `"4"`, every character is a digit, so they evaluate to `3` and `4`. For `"00000"`, every character is `'0'`, so the numeric accumulator stays at `0` rather than returning the length `5`. Tracking the running maximum across these five evaluations yields `5`.

### Why the Baseline Fails

Let $n = |\text{strs}|$ be the number of strings and $L = \max_i |\text{strs}[i]|$ be the maximum string length. A regex-based approach that compiles a pattern per string or throws exceptions on parse failure (such as `try { Integer.parseInt(s) } catch (NumberFormatException e)`) allocates exception stack traces on every alphanumeric string, degrading performance by orders of magnitude when most entries contain letters.

### The Structural Invariant

Define the value function $v(s)$ for a string $s = c_0 c_1 \dots c_{m-1}$ of length $m$:

$$
v(s) =
\begin{cases}
\sum_{j=0}^{m-1} (c_j - \text{'0'}) \cdot 10^{m - 1 - j} & \text{if } \forall j \in [0, m),\; c_j \in [\text{'0'}, \text{'9'}] \\\\
m & \text{otherwise}
\end{cases}
$$

Because $m \le 9$, every all-digit string satisfies $0 \le v(s) \le 999{,}999{,}999 < 2^{31} - 1$, so base-10 accumulation via Horner's rule (`acc = acc * 10 + (c - '0')`) fits inside a signed 32-bit integer with zero overflow risk. Evaluating $v(s)$ in a single left-to-right scan over `s` short-circuits to `s.length` on the first non-digit character, avoiding both exception overhead and extra allocations.

<div class="callout keyidea">
<span class="label">Key idea</span>

Horner's rule (`acc = acc * 10 + digit`) simultaneously validates that every character is a digit and computes the base-10 integer in a single pass with zero heap allocation. The moment a non-digit appears, returning `s.length` exits early.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Strings like `"00000"` consist exclusively of digits and evaluate to `0`, whereas `"0000a"` evaluates to `5`. Standard library parsers such as Kotlin's `toIntOrNull()` accept leading `'+'` or `'-'` signs; this is safe here only because the problem constraints restrict characters to digits and lowercase letters.

</div>

### Intermediate State Progression (`strs = ["alic3", "bob", "3", "4", "00000"]`)

| Index `i` | `strs[i]` | All Digits? | Evaluated Value `v(s)` | Running `maxVal` |
|-----------|-----------|-------------|------------------------|------------------|
| 0 | `"alic3"` | No (`'a'`) | `5` (length) | `5` |
| 1 | `"bob"` | No (`'b'`) | `3` (length) | `5` |
| 2 | `"3"` | Yes | `3` (numeric) | `5` |
| 3 | `"4"` | Yes | `4` (numeric) | `5` |
| 4 | `"00000"` | Yes | `0` (numeric) | `5` |

## Approach 1: Exception-Driven Parsing ($O(n \cdot L)$ with High Constant Factor)

For each string, invoke a throwing integer parser (`Integer.parseInt(s)` in Java or `int(s)` in Python) inside a `try/catch` block and fall back to `s.length` when parsing fails. Although asymptotically $O(n \cdot L)$, constructing exception objects and capturing stack frames for every alphabetic string incurs heavy constant-factor overhead in JVM and C++ runtimes.

## Approach 2: Non-Throwing Single-Pass Scan (Optimal)

```kotlin
class MaximumValueOfAStringIsAnArray {
    fun maximumValue(strs: Array<String>): Int {
        return strs.maxOf {
            val numericValue = it.toIntOrNull()
            numericValue?: it.length
        }
    }
}
```

```java
public class MaximumValueOfAStringIsAnArray {
    public int maximumValue(String[] strs) {
        int maxVal = 0;

        for (String s : strs) {
            maxVal = Math.max(maxVal, evaluate(s));
        }

        return maxVal;
    }

    private int evaluate(String s) {
        int acc = 0;

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c < '0' || c > '9') {
                return s.length();
            }
            acc = acc * 10 + (c - '0');
        }

        return acc;
    }
}
```

```cpp
#include <algorithm>
#include <string>
#include <vector>

class MaximumValueOfAStringIsAnArray {
public:
    int maximumValue(const std::vector<std::string>& strs) {
        int maxVal = 0;

        for (const std::string& s : strs) {
            maxVal = std::max(maxVal, evaluate(s));
        }

        return maxVal;
    }

private:
    int evaluate(const std::string& s) {
        int acc = 0;

        for (char c : s) {
            if (c < '0' || c > '9') {
                return static_cast<int>(s.size());
            }
            acc = acc * 10 + (c - '0');
        }

        return acc;
    }
};
```

```python
class MaximumValueOfAStringIsAnArray:
    def maximum_value(self, strs: list[str]) -> int:
        max_val = 0

        for s in strs:
            val = int(s) if s.isdigit() else len(s)
            if val > max_val:
                max_val = val

        return max_val
```

```rust
impl Solution {
    pub fn maximum_value(strs: Vec<String>) -> i32 {
        let mut max_val = 0;

        for s in &strs {
            let val = match s.parse::<i32>() {
                Ok(num) => num,
                Err(_) => s.len() as i32,
            };
            max_val = max_val.max(val);
        }

        max_val
    }
}
```

## Dry Run

**Input:** `strs = ["alic3", "bob", "3", "4", "00000"]`.

```
s = "alic3" : 'a' is non-digit -> value = 5   | maxVal = 5
s = "bob"   : 'b' is non-digit -> value = 3   | maxVal = 5
s = "3"     : '3' -> acc = 3   -> value = 3   | maxVal = 5
s = "4"     : '4' -> acc = 4   -> value = 4   | maxVal = 5
s = "00000" : all '0' -> acc=0 -> value = 0   | maxVal = 5

Output: 5
```

Every string is inspected at most once per character, and non-digit strings terminate on their first letter.

## Complexity

Let $n = |\text{strs}|$ be the number of strings, $L = \max_i |\text{strs}[i]|$ be the maximum string length, and $N = \sum_{i=0}^{n-1} |\text{strs}[i]|$ be the total number of characters across the input.

**Time.** Each character in every string is visited at most once during classification and base-10 accumulation:

$$
T(n, L) = O(N) \le O(n \cdot L)
$$

**Space.** Only scalar accumulators are allocated:

$$
S(n, L) = O(1)
$$

## Variants and Follow-Ups

- **String to Integer (`atoi`)** ([string-to-integer-atoi.md](string-to-integer-atoi.md)): extends single-pass base-10 parsing to handle whitespace, optional signs, and 32-bit overflow clamping.
- **Valid Number** ([valid-number.md](valid-number.md)): generalizes character classification to a deterministic finite automaton supporting decimals and scientific notation.
- **Unbounded string lengths:** If $|\text{strs}[i]|$ can exceed 9 digits, 32-bit integers overflow; switching the accumulator to 64-bit integers or comparing digit strings lexicographically after stripping leading zeros avoids overflow in $O(N)$ time.
