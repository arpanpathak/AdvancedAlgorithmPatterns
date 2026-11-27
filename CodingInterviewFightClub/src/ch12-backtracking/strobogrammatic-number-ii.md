# 12.17 Strobogrammatic Number II

> **Source**: [`src/main/kotlin/backtracking/Strobogrammatic_Number_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/backtracking/Strobogrammatic_Number_II.kt)
> **Pattern**: mirrored digit pairing · **Core page**

## The Problem

Given a positive integer `n`, return all **length-$n$ strobogrammatic numbers** as strings, in any order. A strobogrammatic number is a numeric string that reads identically when rotated 180 degrees: `'0'`, `'1'`, and `'8'` map to themselves, `'6'` and `'9'` map to each other, and all other digits are invalid. Multi-digit numbers (`n > 1`) may not begin with `'0'`, whereas `"0"` is valid when `n = 1`.

- Constraints: $1 \le n \le 14$.

## Examples

```
Input:  n = 2
Output: ["11", "69", "88", "96"]
Explanation: Wrapping the empty core "" with each valid non-zero outer rotation pair
             ('1'/'1', '6'/'9', '8'/'8', '9'/'6') produces 4 strings. "00" is excluded
             because a multi-digit number cannot have a leading '0'.
```

```
Input:  n = 1
Output: ["0", "1", "8"]
Explanation: A 1-digit number is strobogrammatic if and only if the digit looks
             identical after a 180-degree rotation, which holds only for '0', '1', and '8'.
```

<figure>
<img src="../figures/ch12_strobogrammatic_number_ii.svg" alt="Strobogrammatic Number II diagram"/>
</figure>

## Intuition: Recursive Construction from the Outside In

Walk through `n = 2` and `n = 3` from the center outward. For `n = 2`, the length-0 core is `[""]`; wrapping `""` with each valid outer rotation pair (`("1", "1")`, `("6", "9")`, `("8", "8")`, `("9", "6")`, skipping `("0", "0")` at the outermost layer to prevent leading zeros) produces `["11", "69", "88", "96"]`. For `n = 3`, the length-1 core is `["0", "1", "8"]` (the three digits that look identical upside down), and wrapping each center with those same four non-zero outer pairs produces `4 * 3 = 12` strings such as `"101"`, `"609"`, `"888"`, and `"916"`.

By contrast, enumerating all $10^n$ numeric strings of length $n$ and checking each for 180-degree rotational symmetry is intractable: at $n = 14$, that baseline would inspect $10^{14}$ strings even though only $4 \times 5^6 = 62{,}500$ strobogrammatic numbers exist.

The mathematical invariant that generates *only* valid strobogrammatic strings is **180-degree paired rotational symmetry**: a string $s[0..n - 1]$ of length $n$ reads identically upside down if and only if:
1. Every mirrored endpoint pair `(s[k], s[n - 1 - k])` (for $0 \le k < \lfloor n / 2 \rfloor$) belongs to the 5-element set `{("0","0"), ("1","1"), ("6","9"), ("8","8"), ("9","6")}`.
2. If $n$ is odd, the single middle digit $s[\lfloor n / 2 \rfloor]$ is self-symmetric (`"0"`, `"1"`, or `"8"`).
3. If $n > 1$, the outermost pair is not `("0", "0")` (no leading zero).

Consequently, every length-$n$ strobogrammatic string decomposes recursively into an outer rotation pair wrapping an arbitrary length-$(n - 2)$ strobogrammatic core. In the algorithm, `generateStrobogrammatic(currentLength - 2)` computes the inner cores and prepends/appends `(left, right)`, while the boundary guard `if (currentLength == n && left == "0") continue` blocks leading zeros exclusively at the outermost layer.

<div class="callout keyidea">
<span class="label">Key idea</span>

Shrinking the target length by 2 per recursive level reduces the search space from $10^n$ to $O(5^{n/2})$. Distinguishing the outermost frame (`currentLength == n`) from inner frames (`currentLength < n`) enforces the no-leading-zero rule at the boundary while allowing `"0"` pairs inside multi-digit strings such as `"1001"`.

</div>

```kotlin
val pairs = listOf("0" to "0", "1" to "1", "6" to "9", "8" to "8", "9" to "6")

fun generateStrobogrammatic(currentLength: Int): List<String> {
    if (currentLength == 0) return listOf("")
    if (currentLength == 1) return listOf("0", "1", "8")

    val result = mutableListOf<String>()

    for ((left, right) in pairs) {
        if (currentLength == n && left == "0") continue    // no leading zero

        for (inner in generateStrobogrammatic(currentLength - 2)) {
            result.add(left + inner + right)
        }
    }
    return result
}
```

Tracing `n = 3` and `n = 4` demonstrates how the two base cases (`0` and `1`) feed the outer wrapping layers:

| Call `generate(cur)` | `cur == n`? | Base / Inner Results | Pairs Admitted | Resulting Count | Sample Outputs |
|----------------------|-------------|----------------------|----------------|-----------------|----------------|
| `generate(0)` (for `n = 4`) | No | `[""]` | Base case | `1` | `""` |
| `generate(2)` (for `n = 4`) | No | `[""]` | All 5 (incl. `"00"`) | `5` | `"00", "11", "69", "88", "96"` |
| `generate(4)` (for `n = 4`) | Yes | 5 inner strings | 4 (skip `"00"`) | `4 * 5 = 20` | `"1001", "6009", "8118", ...` |
| `generate(1)` (for `n = 3`) | No | `["0", "1", "8"]` | Base case | `3` | `"0", "1", "8"` |
| `generate(3)` (for `n = 3`) | Yes | 3 inner strings | 4 (skip `"00"`) | `4 * 3 = 12` | `"101", "609", "888", "916", ...` |

<div class="callout warn">
<span class="label">Leading-zero scope trap</span>

Skipping `("0", "0")` unconditionally at *every* recursion depth (omitting the `currentLength == n` check) drops all valid strings containing internal zeros, such as `"1001"` for $n = 4$ or `"8008"`. Conversely, omitting the `currentLength == n` guard entirely emits invalid leading-zero strings such as `"00"` for $n = 2$.

</div>

## Approach 1: Recursive Outside-In Pairing (Optimal)

```kotlin
class Strobogrammatic_Number_II {
    /**
     * @param n target length
     * @return  all length-n strobogrammatic numbers
     */
    fun findStrobogrammatic(n: Int): List<String> {
        val pairs = listOf("0" to "0", "1" to "1", "6" to "9", "8" to "8", "9" to "6")

        fun generateStrobogrammatic(currentLength: Int): List<String> {
            if (currentLength == 0) return listOf("")
            if (currentLength == 1) return listOf("0", "1", "8")

            val result = mutableListOf<String>()

            for ((left, right) in pairs) {
                if (currentLength == n && left == "0") continue

                for (inner in generateStrobogrammatic(currentLength - 2)) {
                    result.add(left + inner + right)
                }
            }
            return result
        }

        return generateStrobogrammatic(n)
    }
}
```

```java
import java.util.*;

public class StrobogrammaticNumberII {
    private static final String[][] PAIRS = {
        {"0", "0"}, {"1", "1"}, {"6", "9"}, {"8", "8"}, {"9", "6"}
    };

    private List<String> generate(int n, int current) {
        if (current == 0) return Arrays.asList("");
        if (current == 1) return Arrays.asList("0", "1", "8");

        List<String> result = new ArrayList<>();

        for (String[] pair : PAIRS) {
            if (current == n && pair[0].equals("0")) continue;

            for (String inner : generate(n, current - 2)) {
                result.add(pair[0] + inner + pair[1]);
            }
        }

        return result;
    }

    /**
     * @param n target length
     * @return  all length-n strobogrammatic numbers
     */
    public List<String> findStrobogrammatic(int n) {
        return generate(n, n);
    }
}
```

```cpp
#include <string>
#include <vector>

class StrobogrammaticNumberII {
    std::vector<std::pair<std::string, std::string>> pairs = {
        {"0", "0"}, {"1", "1"}, {"6", "9"}, {"8", "8"}, {"9", "6"}
    };

    std::vector<std::string> generate(int n, int current) {
        if (current == 0) return {""};
        if (current == 1) return {"0", "1", "8"};

        std::vector<std::string> result;

        for (auto& [l, r] : pairs) {
            if (current == n && l == "0") continue;

            for (auto& inner : generate(n, current - 2)) {
                result.push_back(l + inner + r);
            }
        }

        return result;
    }

public:
    /**
     * @param n target length
     * @return  all length-n strobogrammatic numbers
     */
    std::vector<std::string> findStrobogrammatic(int n) {
        return generate(n, n);
    }
};
```

```python
def find_strobogrammatic(n: int) -> list[str]:
    """
    @param n: target length
    @return:  all length-n strobogrammatic numbers
    """
    pairs = [("0", "0"), ("1", "1"), ("6", "9"), ("8", "8"), ("9", "6")]

    def generate(length: int) -> list[str]:
        if length == 0:
            return [""]
        if length == 1:
            return ["0", "1", "8"]

        result = []

        for left, right in pairs:
            if length == n and left == "0":
                continue

            for inner in generate(length - 2):
                result.append(left + inner + right)

        return result

    return generate(n)
```

```rust
impl Solution {
    /// @param n target length
    /// @return  all length-n strobogrammatic numbers
    pub fn find_strobogrammatic(n: i32) -> Vec<String> {
        let pairs = [("0", "0"), ("1", "1"), ("6", "9"), ("8", "8"), ("9", "6")];

        fn generate(n: i32, current: i32, pairs: &[(&str, &str)]) -> Vec<String> {
            if current == 0 { return vec![String::new()]; }
            if current == 1 { return vec!["0".into(), "1".into(), "8".into()]; }

            let mut result = Vec::new();

            for &(l, r) in pairs {
                if current == n && l == "0" { continue; }

                for inner in generate(n, current - 2, pairs) {
                    result.push(format!("{}{}{}", l, inner, r));
                }
            }

            result
        }

        generate(n, n, &pairs)
    }
}
```

## Dry run

**Input:** `n = 2`.

```
generate(2): pairs: ("0","0") skipped (leading zero).  ("1","1"): inner generate(0) = [""] -> "11".
  ("6","9") -> "69".  ("8","8") -> "88".  ("9","6") -> "96".
Output: ["11","69","88","96"] ✓
```

## Complexity

Let $n$ denote the target length of the strobogrammatic strings.

**Time.** Each recursive step reduces the length by 2 and multiplies the number of strings by up to 5 (4 at the outermost layer), generating $O(5^{n/2})$ strings of length $n$:

$$
T(n) = O(n \cdot 5^{n/2})
$$

Physically, the $\lfloor n/2 \rfloor$ wrapping layers expand into $O(5^{n/2})$ output strings, and concatenating `left + inner + right` copies up to $O(n)$ characters per string at the top layer.

**Space.** Storing the generated output list requires:

$$
S(n) = O(n \cdot 5^{n/2})
$$

Holding the $O(5^{n/2})$ strings of length $n$ dominates memory, while the recursion stack itself has depth $\lfloor n/2 \rfloor + 1 = O(n)$.

## Variants and Follow-Ups

**Strobogrammatic Number** (Part I) is the corresponding decision problem that verifies whether a single given string is strobogrammatic using two pointers moving inward. **Strobogrammatic Number III** extends generation to count all strobogrammatic numbers falling within a numerical range `[low, high]`.

A natural structural question concerns the two base cases: `currentLength == 0` returning `[""]` and `currentLength == 1` returning `["0", "1", "8"]`. When $n$ is even, shrinking by 2 terminates at length 0, providing the empty center wrapped by matched outer pairs. When $n$ is odd, shrinking by 2 terminates at length 1; the single center digit must map to itself under a 180-degree rotation, and only `'0'`, `'1'`, and `'8'` satisfy that self-symmetry property.
