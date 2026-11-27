# 9.27 Multiply Strings

> **Source:** [`src/main/kotlin/math/MultiplyStrings.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/MultiplyStrings.kt)
> **Pattern:** digit-by-digit multiplication · **Core page**

## The Problem

Given two non-negative integers represented as strings `num1` and `num2`, return their product as a string without using arbitrary-precision integer libraries or converting the inputs directly to integers.

- Constraints: lengths $\le 200$.

## Examples

```
Input:  num1 = "123", num2 = "456"
Output: "56088"
Explanation: Multiplying 123 by each digit of 456 with its place value:
             - 123 * 6   = 738
             - 123 * 50  = 6150
             - 123 * 400 = 49200
             Summing the partial products gives 738 + 6150 + 49200 = 56088 -> "56088".
```

```
Input:  num1 = "999", num2 = "0"
Output: "0"
Explanation: Any integer multiplied by 0 equals 0.
             Stripping leading zeros from the product buffer yields the single digit "0" rather than "0000".
```

<figure>
<img src="../figures/ch09_multiply_strings.svg" alt="Multiply Strings diagram"/>
</figure>

## Intuition: Grade-School Multiplication into an Integer Array

Consider multiplying `num1 = "123"` by `num2 = "456"` in a 6-slot integer array initialized to `[0, 0, 0, 0, 0, 0]`. Multiplying the rightmost digits `3 * 6 = 18` places the ones digit `8` at index `5` and carries `1` into index `4`. Because every pair of digits `(num1[i], num2[j])` contributes to a fixed pair of adjacent columns, all partial products can accumulate directly inside one array instead of building and adding intermediate strings.

### Why Direct Integer Conversion and Partial-String Addition Fail

Let $n = |\text{num1}|$ and $m = |\text{num2}|$ be the digit counts of the two input strings. Converting `num1` and `num2` into fixed-width 32-bit or 64-bit integers fails immediately under the problem constraints. Inputs of up to $200$ digits represent values as large as $10^{200} - 1$, exceeding the 64-bit signed maximum $2^{63} - 1 \approx 9.22 \times 10^{18}$. A second straightforward baseline simulates grade-school multiplication by generating $m$ shifted partial-product strings (one per digit of `num2`) and repeatedly adding them via string addition. Allocating and copying intermediate strings across $m$ additions incurs heavy memory churn and duplicates carry-propagation logic.

### Positional Weight Invariant

Let $A$ and $B$ denote the non-negative integers represented by `num1` (of length $n$) and `num2` (of length $m$). Writing $d_i = \text{num1}[i] - \text{'0'}$ for the $i$-th digit of `num1` from the left and $e_j = \text{num2}[j] - \text{'0'}$ for the $j$-th digit of `num2` from the left gives their base-10 expansions:

$$
A = \sum_{i=0}^{n-1} d_i \cdot 10^{n-1-i}, \qquad B = \sum_{j=0}^{m-1} e_j \cdot 10^{m-1-j}.
$$

In these sums, index $0$ holds the most-significant digit and the rightmost index holds the ones place. Because $A < 10^n$ and $B < 10^m$, their product satisfies $A \cdot B < 10^{n+m}$, so a zero-initialized integer array `result` of length $n + m$ (where slot `k` represents weight $10^{n+m-1-k}$) holds every digit of the product. Multiplying `num1[i]` by `num2[j]` produces a term with positional weight:

$$
10^{(n-1-i) + (m-1-j)} = 10^{(n+m-1) - (i+j+1)}.
$$

Physically, this exponent match maps the product of `num1[i]` and `num2[j]` straight to two adjacent array slots: the units digit of `(num1[i] - '0') * (num2[j] - '0') + result[i + j + 1]` is written to `result[i + j + 1]`, and its tens carry is added into `result[i + j]`. Iterating `i` and `j` from right to left ensures that `result[i + j + 1]` is reduced to a single digit in $[0, 9]$ before the sweep moves past it, while any intermediate value stored in `result[i + j]` stays bounded by $9 \cdot 9 + 9 + 9 = 99$, preventing 32-bit integer overflow.

<div class="callout keyidea">
<span class="label">Key idea</span>

Mapping each digit pair `(i, j)` directly to accumulator slots `i + j + 1` (units) and `i + j` (carry) collapses all $m$ shifted partial products into a single $O(n + m)$ integer array without allocating intermediate strings.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Two boundary conditions require care. First, if either operand equals `"0"`, the accumulator contains only zeros, so trimming leading zeros yields an empty string unless `"0"` is returned explicitly. Second, `result[i + j]` may temporarily hold a two-digit carry value greater than `9`; this remains safe because subsequent iterations add `result[i + j]` into `sum` and split it via `sum % 10` and `sum / 10`.

</div>

### Step-by-Step State Progression

Tracing `num1 = "23"` ($n = 2$) and `num2 = "45"` ($m = 2$) into `result` of length $4$ (initialized to `[0, 0, 0, 0]`):

| Step | `(i, j)` | Digits (`num1[i] * num2[j]`) | `sum = product + result[i + j + 1]` | `result[i + j + 1]` | `result[i + j]` (after carry) | `result` Array |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `(1, 1)` | `3 * 5 = 15` | `15 + 0 = 15` | `5` | `0 + 1 = 1` | `[0, 0, 1, 5]` |
| 2 | `(1, 0)` | `3 * 4 = 12` | `12 + 1 = 13` | `3` | `0 + 1 = 1` | `[0, 1, 3, 5]` |
| 3 | `(0, 1)` | `2 * 5 = 10` | `10 + 3 = 13` | `3` | `1 + 1 = 2` | `[0, 2, 3, 5]` |
| 4 | `(0, 0)` | `2 * 4 = 8` | `8 + 2 = 10` | `0` | `0 + 1 = 1` | `[1, 0, 3, 5]` |

Joining the array and trimming leading zeros produces `"1035"`.

```kotlin
val result = IntArray(num1.length + num2.length)

for (i in num1.indices.reversed()) {
    for (j in num2.indices.reversed()) {
        val product = (num1[i] - '0') * (num2[j] - '0')
        val sum = product + result[i + j + 1]

        result[i + j + 1] = sum % 10
        result[i + j] += sum / 10
    }
}

return result.joinToString("").trimStart('0').ifEmpty { "0" }
```

## Approach 1: Integer-Array Accumulation (Optimal)

```kotlin
class MultiplyStrings {
    /**
     * @param num1 first number
     * @param num2 second number
     * @return     product string
     */
    fun multiply(num1: String, num2: String): String {
        if (num1 == "0" || num2 == "0") return "0"

        val result = IntArray(num1.length + num2.length)

        for (i in num1.indices.reversed()) {
            for (j in num2.indices.reversed()) {
                val product = (num1[i] - '0') * (num2[j] - '0')
                val sum = product + result[i + j + 1]

                result[i + j + 1] = sum % 10
                result[i + j] += sum / 10
            }
        }

        return result.joinToString("").trimStart('0').ifEmpty { "0" }
    }
}
```

```java
public class MultiplyStrings {
    /**
     * @param num1 first number
     * @param num2 second number
     * @return     product string
     */
    public String multiply(String num1, String num2) {
        if (num1.equals("0") || num2.equals("0")) return "0";

        int[] result = new int[num1.length() + num2.length()];

        for (int i = num1.length() - 1; i >= 0; i--) {
            for (int j = num2.length() - 1; j >= 0; j--) {
                int product = (num1.charAt(i) - '0') * (num2.charAt(j) - '0');
                int sum = product + result[i + j + 1];

                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        StringBuilder sb = new StringBuilder();

        for (int d : result) {
            if (!(sb.length() == 0 && d == 0)) sb.append(d);
        }

        return sb.length() == 0 ? "0" : sb.toString();
    }
}
```

```cpp
#include <string>
#include <vector>

class MultiplyStrings {
public:
    /**
     * @param num1 first number
     * @param num2 second number
     * @return     product string
     */
    std::string multiply(std::string num1, std::string num2) {
        if (num1 == "0" || num2 == "0") return "0";

        std::vector<int> result(num1.size() + num2.size(), 0);

        for (int i = num1.size() - 1; i >= 0; i--) {
            for (int j = num2.size() - 1; j >= 0; j--) {
                int product = (num1[i] - '0') * (num2[j] - '0');
                int sum = product + result[i + j + 1];

                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        std::string out;
        bool started = false;

        for (int d : result) {
            if (d != 0) started = true;
            if (started) out += char('0' + d);
        }

        return out.empty() ? "0" : out;
    }
};
```

```python
def multiply(num1: str, num2: str) -> str:
    """
    @param num1: first number
    @param num2: second number
    @return:     product string
    """
    if num1 == "0" or num2 == "0":
        return "0"

    result = [0] * (len(num1) + len(num2))

    for i in range(len(num1) - 1, -1, -1):
        for j in range(len(num2) - 1, -1, -1):
            product = int(num1[i]) * int(num2[j])
            total = product + result[i + j + 1]

            result[i + j + 1] = total % 10
            result[i + j] += total // 10

    out = "".join(map(str, result)).lstrip("0")
    return out or "0"
```

```rust
impl Solution {
    /// @param num1 first number
    /// @param num2 second number
    /// @return     product string
    pub fn multiply(num1: String, num2: String) -> String {
        if num1 == "0" || num2 == "0" {
            return "0".to_string();
        }

        let (a, b) = (num1.as_bytes(), num2.as_bytes());
        let mut result = vec![0u32; a.len() + b.len()];

        for i in (0..a.len()).rev() {
            for j in (0..b.len()).rev() {
                let product = u32::from(a[i] - b'0') * u32::from(b[j] - b'0');
                let sum = product + result[i + j + 1];
                result[i + j + 1] = sum % 10;
                result[i + j] += sum / 10;
            }
        }

        let out: String = result
            .into_iter()
            .skip_while(|&d| d == 0)
            .map(|d| (b'0' + d as u8) as char)
            .collect();
        if out.is_empty() { "0".to_string() } else { out }
    }
}
```

## Dry Run

**Input:** `"123" × "456"`.

```
i=2 (3): j=2 (6): p=18, s=18+0=18 -> result[5]=8, result[4]=1.  j=1 (5): 15+1=16 -> result[4]=6, result[3]=1.
  j=0 (4): 12+1=13 -> result[3]=3, result[2]=1.
i=1 (2): j=2: 12+1=13 -> result[4]=3, result[3]=1.  j=1: 10+3=13 -> result[3]=3, result[2]=1.
  j=0: 8+1=9 -> result[2]=9.
i=0 (1): j=2: 6+3=9 -> result[3]=9.  j=1: 5+9=14 -> result[2]=4, result[1]=1.  j=0: 4+1=5 -> result[1]=5.
result: [0,5,6,0,8,8] -> "56088" ✓
```

## Complexity

Let $n = |\text{num1}|$ and $m = |\text{num2}|$ be the lengths of the two input strings.

**Time.** Every pair of digits `(i, j)` is multiplied and accumulated into `result` once:

$$
T(n, m) = O(n \cdot m)
$$

**Space.** The integer accumulator array of length $n + m$ (plus the output string of at most $n + m$ characters):

$$
S(n, m) = O(n + m)
$$

## Variants and Follow-Ups

- **Add Strings** ([9.x](add-strings.md)): digit-by-digit addition with carry propagation.
- **Interview follow-up:** "Why do partial products map to indices `i + j` and `i + j + 1`?" Because `num1[i]` has positional weight $10^{n - 1 - i}$ and `num2[j]` has weight $10^{m - 1 - j}$, their product has weight $10^{(n + m - 1) - (i + j + 1)}$. Consequently, the units digit of the two-digit partial product belongs at index `i + j + 1`, and the tens carry belongs at index `i + j`.
