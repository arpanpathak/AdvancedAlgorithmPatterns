# 9.28 Add Binary

> **Source**: [`src/main/kotlin/math/binary/AddBinary.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/binary/AddBinary.kt)
> **Pattern**: carry walk · **Core page**

## The Problem

Given two non-empty binary strings `a` and `b` representing non-negative integers in base 2, return their sum as a binary string. Neither input contains leading zeros except for the string `"0"` itself, and the returned sum must also omit leading zeros (unless the sum is zero). Because inputs can contain up to $10^4$ bits, the addition cannot rely on fixed-width 32-bit or 64-bit integer conversion.

- Constraints: $1 \le |a|, |b| \le 10^4$; each string consists of `'0'` and `'1'` characters only, with no leading zeros except `"0"`.

## Examples

```
Input:  a = "11", b = "1"
Output: "100"
Explanation: In base 10, "11" is 3 and "1" is 1, so their sum is 4 ("100" in base 2).
             Bit-by-bit from right to left:
             - Bit 0: 1 + 1 = 2 -> write 0, carry 1.
             - Bit 1: 1 + 0 + carry 1 = 2 -> write 0, carry 1.
             - Final carry: write 1 -> reversing "001" yields "100".
```

```
Input:  a = "1010", b = "1011"
Output: "10101"
Explanation: In base 10, "1010" is 10 and "1011" is 11, so their sum is 21 ("10101").
             Bit-by-bit from right to left:
             - Bit 0: 0 + 1 = 1 -> write 1, carry 0.
             - Bit 1: 1 + 1 + 0 = 2 -> write 0, carry 1.
             - Bit 2: 0 + 0 + 1 = 1 -> write 1, carry 0.
             - Bit 3: 1 + 1 + 0 = 2 -> write 0, carry 1.
             - Final carry: write 1 -> reversing "10101" yields "10101".
```

<figure>
<img src="../figures/ch09_add_binary.svg" alt="Add Binary diagram"/>
</figure>

## Intuition: Right-to-Left Carry Propagation Over Bits

Adding `a = "11"` and `b = "1"` works just like paper-and-pencil addition aligned at the right edge. In the rightmost column, `1 + 1 = 2`, which writes `'0'` and carries `1` into the next column to the left. The second column adds `1 + 0 + 1 = 2`, again writing `'0'` and carrying `1` left. With both strings exhausted, the leftover carry of `1` writes a final `'1'`. Reading the emitted bits `"001"` in reverse order produces the sum `"100"`.

Two common baselines break down on large inputs. Converting `a` and `b` into fixed-width machine integers fails because signed 64-bit integers overflow once a binary string exceeds 63 bits, whereas inputs reach $10^4$ bits. A second baseline adds bit by bit but prepends each output bit to the front of a string buffer; letting $n = |a|$ and $m = |b|$ be the lengths of the two strings, each front insertion shifts all previously written bits rightward and degrades total time from $O(\max(n, m))$ to $\Theta(\max(n, m)^2)$.

Positional binary arithmetic provides the invariant that avoids both bottlenecks. Let $n = |a|$ and $m = |b|$ denote the input lengths, and index columns from right to left starting at $k = 0$. At column $k$, let $a_k, b_k \in \{0, 1\}$ be the bits of `a` and `b` (treating out-of-range positions as $0$), let $c_k \in \{0, 1\}$ be the incoming carry (with $c_0 = 0$), let $r_k \in \{0, 1\}$ be the emitted result bit, and let $c_{k+1} \in \{0, 1\}$ be the outgoing carry. Representing `a` as $\sum_{k=0}^{n-1} a_k 2^k$ and `b` as $\sum_{k=0}^{m-1} b_k 2^k$, column $k$ satisfies the recurrence:

$$
a_k + b_k + c_k = 2 c_{k+1} + r_k, \qquad a_k, b_k, c_k \in \{0, 1\}
$$

In the algorithm, each loop iteration computes `sum = a_k + b_k + c_k` (which lies in $\{0, 1, 2, 3\}$), appends the emitted bit $r_k = \text{sum} \bmod 2$ to the end of the buffer, updates the outgoing carry to $c_{k+1} = \lfloor \text{sum} / 2 \rfloor$, and steps both pointers `i` and `j` one position leftward:

```kotlin
val result = StringBuilder()
var (i, j) = a.lastIndex to b.lastIndex
var carry = 0

while (i >= 0 || j >= 0 || carry > 0) {
    var sum = carry
    if (i >= 0) sum += a[i--] - '0'
    if (j >= 0) sum += b[j--] - '0'

    result.append(sum % 2)
    carry = sum / 2
}
return result.reverse().toString()
```

Appending each bit $r_k$ to the end of a mutable buffer costs $O(1)$ amortized time per column, and a single reversal at termination restores most-significant-first order in linear time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Base-2 column addition preserves the invariant $c_{k+1} = \lfloor (a_k + b_k + c_k) / 2 \rfloor \in \{0, 1\}$ across arbitrarily long strings. Decoupling bit propagation from machine word width and reversing once at the end achieves $O(\max(|a|, |b|))$ time and space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Omitting `carry > 0` from the `while` condition drops the leading `'1'` whenever the most-significant column overflows (for example, `"11" + "1" = "100"`). Likewise, failing to guard `i >= 0` and `j >= 0` independently causes an out-of-bounds read whenever `a` and `b` have unequal lengths.

</div>

The following table traces the intermediate loop state for `a = "1011"` ($11_{10}$) and `b = "111"` ($7_{10}$):

| Step | `i` (`a[i]`) | `j` (`b[j]`) | Incoming `carry` | `sum` | Emitted bit (`sum % 2`) | Outgoing `carry` (`sum / 2`) | `result` buffer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `3` (`'1'`) | `2` (`'1'`) | `0` | `2` | `'0'` | `1` | `"0"` |
| 2 | `2` (`'1'`) | `1` (`'1'`) | `1` | `3` | `'1'` | `1` | `"01"` |
| 3 | `1` (`'0'`) | `0` (`'1'`) | `1` | `2` | `'0'` | `1` | `"010"` |
| 4 | `0` (`'1'`) | `-1` (`0`) | `1` | `2` | `'0'` | `1` | `"0100"` |
| 5 | `-1` (`0`) | `-1` (`0`) | `1` | `1` | `'1'` | `0` | `"01001"` |

Reversing `"01001"` produces `"10010"` ($18_{10}$).

## Approach 1: Carry Walk (Reference Implementation, Optimal)

```kotlin
class AddBinary {
    /**
     * @param a first binary string
     * @param b second binary string
     * @return  sum binary string
     */
    fun addBinary(a: String, b: String): String {
        val result = StringBuilder()
        var (i, j) = a.lastIndex to b.lastIndex
        var carry = 0

        while (i >= 0 || j >= 0 || carry > 0) {
            var sum = carry
            if (i >= 0) sum += a[i--] - '0'
            if (j >= 0) sum += b[j--] - '0'

            result.append(sum % 2)
            carry = sum / 2
        }
        return result.reverse().toString()
    }
}
```

```java
public class AddBinary {
    /**
     * @param a first binary string
     * @param b second binary string
     * @return  sum binary string
     */
    public String addBinary(String a, String b) {
        StringBuilder sb = new StringBuilder();
        int i = a.length() - 1, j = b.length() - 1, carry = 0;

        while (i >= 0 || j >= 0 || carry > 0) {
            int sum = carry;
            if (i >= 0) sum += a.charAt(i--) - '0';
            if (j >= 0) sum += b.charAt(j--) - '0';

            sb.append(sum % 2);
            carry = sum / 2;
        }

        return sb.reverse().toString();
    }
}
```

```cpp
#include <string>
#include <algorithm>

class AddBinary {
public:
    /**
     * @param a first binary string
     * @param b second binary string
     * @return  sum binary string
     */
    std::string addBinary(std::string a, std::string b) {
        std::string result;
        int i = a.size() - 1, j = b.size() - 1, carry = 0;

        while (i >= 0 || j >= 0 || carry) {
            int sum = carry;
            if (i >= 0) sum += a[i--] - '0';
            if (j >= 0) sum += b[j--] - '0';

            result += char('0' + sum % 2);
            carry = sum / 2;
        }
        std::reverse(result.begin(), result.end());
        return result;
    }
};
```

```python
def add_binary(a: str, b: str) -> str:
    """
    @param a: first binary string
    @param b: second binary string
    @return:  sum binary string
    """
    result = []
    i, j = len(a) - 1, len(b) - 1
    carry = 0

    while i >= 0 or j >= 0 or carry:
        total = carry
        if i >= 0:
            total += int(a[i])
            i -= 1
        if j >= 0:
            total += int(b[j])
            j -= 1

        result.append(str(total % 2))
        carry = total // 2

    return "".join(reversed(result))
```

```rust
impl Solution {
    /// @param a first binary string
    /// @param b second binary string
    /// @return  sum binary string
    pub fn add_binary(a: String, b: String) -> String {
        let (a, b) = (a.as_bytes(), b.as_bytes());
        let (mut i, mut j, mut carry) = (a.len(), b.len(), 0u8);
        let mut result = String::with_capacity(a.len().max(b.len()) + 1);

        while i > 0 || j > 0 || carry > 0 {
            let mut sum = carry;
            if i > 0 {
                i -= 1;
                sum += a[i] - b'0';
            }
            if j > 0 {
                j -= 1;
                sum += b[j] - b'0';
            }
            result.push((b'0' + (sum % 2)) as char);
            carry = sum / 2;
        }

        result.chars().rev().collect()
    }
}
```

## Dry Run

**Input:** `a = "11"`, `b = "1"`.

```
i=1, j=0: sum = 0+1+1 = 2 -> append 0, carry 1.  i=0: sum = 1+1 = 2 -> append 0, carry 1.
carry: sum = 1 -> append 1.  "001" reversed -> "100" ✓
```

## Complexity

Let $n = |a|$ and $m = |b|$ be the lengths of the two input strings.

**Time.** The loop executes at most $\max(n, m) + 1$ iterations, performing constant work per column, followed by one linear reversal of the output buffer:

$$
T(n, m) = O(\max(n, m))
$$

**Space.** The mutable buffer stores at most $\max(n, m) + 1$ output bits:

$$
S(n, m) = O(\max(n, m))
$$

## Variants and Follow-Ups

- **Add Strings** ([9.13](add-strings.md)): The base-10 counterpart using identical carry propagation.
- **Interview follow-up:** "Why include `carry > 0` in the loop condition?" When the most-significant bits overflow (for example, `1 + 1 = 10`), an extra carry bit remains after both input pointers are exhausted. Including `carry > 0` in the loop guard emits that final leading `'1'` without requiring a post-loop conditional branch.
