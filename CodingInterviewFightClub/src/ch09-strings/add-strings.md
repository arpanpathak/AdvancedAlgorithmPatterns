# 9.13 Add Strings

> **Source:** [`src/main/kotlin/math/AddStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/AddStrings.kt)
> **Pattern:** digit-wise addition without conversion · **Core page**

## The Problem

Given two non-negative integers represented as strings `num1` and `num2`, return their sum as a string without converting the entire inputs directly to fixed-width integer types.

- Constraints: $1 \le |num1|, |num2| \le 10^4$; both strings contain ASCII decimal digits only.

## Examples

```
Input:  num1 = "11", num2 = "123"
Output: "134"
Explanation: Adding column by column from right to left:
             - Ones: 1 + 3 = 4 (carry 0).
             - Tens: 1 + 2 + 0 = 3 (carry 0).
             - Hundreds: 0 + 1 + 0 = 1 (carry 0).
             Reversing the emitted digits "431" gives "134".
```

```
Input:  num1 = "456", num2 = "77"
Output: "533"
Explanation: Adding column by column from right to left:
             - Ones: 6 + 7 = 13 -> write 3, carry 1.
             - Tens: 5 + 7 + carry 1 = 13 -> write 3, carry 1.
             - Hundreds: 4 + 0 + carry 1 = 5 -> write 5, carry 0.
             Reversing the emitted digits "335" gives "533".
```

<figure>
<img src="../figures/ch09_add_strings.svg" alt="Add Strings diagram"/>
</figure>

## Intuition: Right-to-Left Carry Loop on Strings

Adding `num1 = "456"` and `num2 = "77"` mirrors paper-and-pencil addition starting from the rightmost digits. In the ones column, `6 + 7 = 13`, which writes `'3'` and carries `1` left. In the tens column, `5 + 7 + 1 = 13` again writes `'3'` and carries `1` left. In the hundreds column, `"77"` has run out of digits, so the algorithm treats its missing digit as `0` and computes `4 + 0 + 1 = 5`, writing `'5'` with carry `0`. Reversing the collected digits `"335"` yields the final sum `"533"`.

Two common baselines fail under the input constraints. Parsing `num1` and `num2` into fixed-width integers overflows because a signed 64-bit integer holds at most 19 decimal digits ($2^{63} - 1 \approx 9.22 \times 10^{18}$), whereas the inputs can reach $10^4$ digits. A second baseline adds column by column but prepends each output digit at index `0` of a mutable string; letting $L = \max(|num1|, |num2|)$ be the longer input length, shifting all previously emitted digits on every iteration incurs $\sum_{k=1}^{L} k = \Theta(L^2)$ character copies.

Base-10 positional arithmetic yields a carry invariant that eliminates both bottlenecks. At column $k$ from the right, let $d_1, d_2 \in \{0, \dots, 9\}$ be the digits of `num1` and `num2` (using $0$ once a string is exhausted), let $c_k \in \{0, 1\}$ be the incoming carry (with $c_0 = 0$), let $r_k \in \{0, \dots, 9\}$ be the emitted result digit, and let $c_{k+1} \in \{0, 1\}$ be the outgoing carry forwarded to column $k + 1$. These quantities satisfy:

$$
d_1 + d_2 + c_k = 10 c_{k+1} + r_k, \qquad 0 \le d_1 + d_2 + c_k \le 19
$$

In each loop iteration, the algorithm computes `sum = d_1 + d_2 + c_k`, appends the emitted digit $r_k = \text{sum} \bmod 10$ to a `StringBuilder`, updates the carry to $c_{k+1} = \lfloor \text{sum} / 10 \rfloor$ (which stays strictly in $\{0, 1\}$ because $\text{sum} \le 19$), and steps pointers `i` and `j` one position leftward. This mirrors the linked-list carry loop in [Add Two Numbers](../ch04-linked-lists/add-two-numbers.md):

```kotlin
var (i, j) = num1.length - 1 to num2.length - 1
var carry = 0
val sb = StringBuilder()

while (i >= 0 || j >= 0 || carry != 0) {
    val digit1 = if (i >= 0) num1[i--] - '0' else 0
    val digit2 = if (j >= 0) num2[j--] - '0' else 0
    val sum = digit1 + digit2 + carry
    carry = sum / 10
    sb.append(sum % 10)
}
return sb.reverse().toString()
```

**Why `char - '0'`?** Because ASCII decimal digits occupy contiguous code points (`'0'` is 48 through `'9'` at 57), subtracting `'0'` converts a character to its numeric value in constant time (`'5' - '0' = 5`). Guarding each access with `i >= 0` or `j >= 0` substitutes `0` when the shorter string is exhausted.

**Why append in reverse order and call `reverse()` once?** Digits are produced least-significant first, whereas decimal notation orders digits most-significant first. Appending to the end of a dynamic buffer is $O(1)$ amortized per digit, and a single final reversal restores the required order in $O(\max(|num1|, |num2|))$ total time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Column-wise base-10 addition maintains the invariant $c_k \in \{0, 1\}$ across arbitrarily long strings. Combining $O(1)$ ASCII digit extraction (`char - '0'`) with tail appends and a single final reversal achieves $O(\max(|num1|, |num2|))$ time without numeric overflow.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Terminating the loop when `i < 0 && j < 0` without checking `carry != 0` truncates the leading `'1'` whenever the sum has one more digit than either operand (for example, `"999" + "1" = "1000"`). Reading `num1[i]` or `num2[j]` without an index guard causes an out-of-bounds error when operand lengths differ.

</div>

The following table traces the loop state for `num1 = "456"` and `num2 = "77"`:

| Step | `i` (`digit1`) | `j` (`digit2`) | Incoming `carry` | `sum` | Emitted digit (`sum % 10`) | Outgoing `carry` (`sum / 10`) | `sb` buffer |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `2` (`6`) | `1` (`7`) | `0` | `13` | `'3'` | `1` | `"3"` |
| 2 | `1` (`5`) | `0` (`7`) | `1` | `13` | `'3'` | `1` | `"33"` |
| 3 | `0` (`4`) | `-1` (`0`) | `1` | `5` | `'5'` | `0` | `"335"` |

Reversing `"335"` produces `"533"`.

## Approach 1: Direct Integer Conversion (Overflow Failure)

Parsing `num1` and `num2` with fixed-width integer types such as 64-bit `Long` overflows once inputs exceed 19 digits, failing well below the $10^4$-digit upper bound. Arbitrary-precision libraries bypass the algorithmic objective of the problem.

## Approach 2: Digit-Wise Carry (Reference Implementation, Optimal)

```kotlin
class AddStrings {
    /**
     * @param num1 first number as a string
     * @param num2 second number as a string
     * @return     their sum as a string
     */
    fun addStrings(num1: String, num2: String): String {
        val sb = StringBuilder()
        var (i, j) = num1.length - 1 to num2.length - 1
        var carry = 0

        while (i >= 0 || j >= 0 || carry != 0) {
            val digit1 = if (i >= 0) num1[i--] - '0' else 0
            val digit2 = if (j >= 0) num2[j--] - '0' else 0

            val sum = digit1 + digit2 + carry
            carry = sum / 10
            sb.append(sum % 10)
        }
        return sb.reverse().toString()
    }
}
```

```java
public class AddStrings {
    /**
     * @param num1 first number as a string
     * @param num2 second number as a string
     * @return     their sum as a string
     */
    public String addStrings(String num1, String num2) {
        StringBuilder sb = new StringBuilder();
        int i = num1.length() - 1, j = num2.length() - 1, carry = 0;

        while (i >= 0 || j >= 0 || carry != 0) {
            int d1 = i >= 0 ? num1.charAt(i--) - '0' : 0;
            int d2 = j >= 0 ? num2.charAt(j--) - '0' : 0;
            int sum = d1 + d2 + carry;
            carry = sum / 10;
            sb.append(sum % 10);
        }

        return sb.reverse().toString();
    }
}
```

```cpp
#include <string>
#include <algorithm>

class AddStrings {
public:
    /**
     * @param num1 first number as a string
     * @param num2 second number as a string
     * @return     their sum as a string
     */
    std::string addStrings(std::string num1, std::string num2) {
        std::string result;
        int i = num1.size() - 1, j = num2.size() - 1, carry = 0;

        while (i >= 0 || j >= 0 || carry) {
            int d1 = i >= 0 ? num1[i--] - '0' : 0;
            int d2 = j >= 0 ? num2[j--] - '0' : 0;
            int sum = d1 + d2 + carry;
            carry = sum / 10;
            result += (char)('0' + sum % 10);
        }
        std::reverse(result.begin(), result.end());
        return result;
    }
};
```

```python
def add_strings(num1: str, num2: str) -> str:
    """
    @param num1: first number as a string
    @param num2: second number as a string
    @return:     their sum as a string
    """
    i, j = len(num1) - 1, len(num2) - 1
    carry = 0
    result = []

    while i >= 0 or j >= 0 or carry:
        d1 = int(num1[i]) if i >= 0 else 0
        d2 = int(num2[j]) if j >= 0 else 0
        total = d1 + d2 + carry
        carry = total // 10
        result.append(str(total % 10))
        i -= 1
        j -= 1

    return "".join(reversed(result))
```

```rust
impl Solution {
    /// @param num1 first number as a string
    /// @param num2 second number as a string
    /// @return     their sum as a string
    pub fn add_strings(num1: String, num2: String) -> String {
        let (b1, b2) = (num1.as_bytes(), num2.as_bytes());
        let (mut i, mut j, mut carry) = (b1.len(), b2.len(), 0u8);
        let mut result = String::with_capacity(b1.len().max(b2.len()) + 1);

        while i > 0 || j > 0 || carry > 0 {
            let mut sum = carry;
            if i > 0 {
                i -= 1;
                sum += b1[i] - b'0';
            }
            if j > 0 {
                j -= 1;
                sum += b2[j] - b'0';
            }
            carry = sum / 10;
            result.push((b'0' + sum % 10) as char);
        }

        result.chars().rev().collect()
    }
}
```

## Dry Run

**Input:** `num1 = "456"`, `num2 = "77"`.

```
i=2 ('6'), j=1 ('7'), carry=0: sum = 6+7+0 = 13.  carry=1.  sb="3".  i=1, j=0
i=1 ('5'), j=0 ('7'), carry=1: sum = 5+7+1 = 13.  carry=1.  sb="33".  i=0, j=-1
i=0 ('4'), j<0,     carry=1: sum = 4+0+1 = 5.   carry=0.  sb="335".  i=-1
i<0, j<0, carry=0 -> stop.  reverse: "533" ✓
```

The index guard `j >= 0` supplies `0` for the missing hundreds digit of `"77"`, while the carry from the tens column propagates into the hundreds column. Inputs such as `"11"` and `"123"` follow the same trace to produce `"134"`, scaling linearly to $10^4$-digit operands without numeric overflow.

## Complexity

Let $n = \max(|num1|, |num2|)$ be the length of the longer input string.

**Time.** The carry loop executes at most $n + 1$ iterations of $O(1)$ work each, followed by one linear reversal of the output buffer:

$$
T(n) = O(\max(|num1|, |num2|))
$$

**Space.** The output string buffer stores at most $n + 1$ characters:

$$
S = O(\max(|num1|, |num2|))
$$

## Variants and Follow-Ups

- **Add Two Numbers** ([4.7](../ch04-linked-lists/add-two-numbers.md)): The linked-list counterpart using an identical carry loop.
- **Multiply Strings** ([9.27](multiply-strings.md)): Extends digit-wise arithmetic to multiplication by accumulating partial products into an index-addressed array.
- **Interview follow-up:** "Why is `char - '0'` preferred over string-to-integer parsing per character?" Because ASCII digits are contiguous (`'0'` is 48 and `'9'` is 57), subtracting `'0'` performs an $O(1)$ arithmetic conversion with zero allocation overhead.
