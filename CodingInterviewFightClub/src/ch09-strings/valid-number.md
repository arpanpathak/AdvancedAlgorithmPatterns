# 9.31 Valid Number

> **Source:** [`src/main/kotlin/string/ValidNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ValidNumber.kt)
> **Pattern:** State-machine scan · **Core page**

## The Problem

Given a string `s`, determine whether `s` represents a valid decimal number, permitting optional leading signs, a single decimal point, and an optional scientific-notation exponent (`e` or `E`) followed by a signed or unsigned integer.

- Constraints: $1 \le n \le 20$, where $n$ is the length of `s`.

## Examples

```
Input:  s = "2e10"
Output: true
Explanation: "2" is a valid integer before 'e', and "10" is a valid integer exponent after 'e'.
```

```
Input:  s = "-.7e+2"
Output: true
Explanation: Leading sign '-' precedes the valid decimal ".7" (digits after '.'), followed by exponent 'e'
             and signed integer "+2".
```

```
Input:  s = "1e"
Output: false
Explanation: The exponent marker 'e' must be followed by at least one decimal digit, but the string ends immediately.
```

```
Input:  s = "."
Output: false
Explanation: A decimal point alone contains zero digits before or after '.', so it is not a valid number.
```

<figure>
<img src="../figures/ch09_valid_number.svg" alt="Valid Number diagram"/>
</figure>

## Intuition: Four Boolean State Flags in a Single Scan

Compare `"2e10"` (valid) with `"1e"` and `"."` (invalid). Reading `"2e10"` from left to right, `'2'` establishes a valid significand, `'e'` starts an exponent section that requires at least one trailing digit, and `'1'` and `'0'` satisfy that requirement. On `"1e"`, the input ends before any exponent digit appears; on `"."`, no digit appears anywhere in the string.

Ad hoc string splitting on `'e'` or `'.'` followed by nested conditionals breaks down under the combinatorial edge cases of decimal grammar: `".1"` and `"3."` are valid, `"."` and `".e1"` are invalid, `"+-3"` and `"1e+2.5"` are invalid, and `"-90E3"` is valid. Relying on built-in floating-point parsers (such as `Double.parseDouble`) is also incorrect because language runtimes accept tokens such as `"NaN"`, `"Infinity"`, or trailing type suffixes (`"1d"`, `"2f"`) that violate the problem grammar.

Because valid numbers form a regular language, a deterministic finite automaton (DFA) recognizes them in one left-to-right pass with $O(1)$ state. Rather than encoding an explicit transition matrix, the algorithm factors the automaton state into four boolean invariants updated at each character index `i`:

1. `hasNum`: at least one digit has been observed in the significand (or overall).
2. `hasDot`: a decimal point has been observed; a second `'.'` or any `'.'` after `'e'`/`'E'` is rejected immediately.
3. `hasE`: an exponent marker (`'e'` or `'E'`) has been observed; it requires `hasNum == true` beforehand and may appear at most once.
4. `hasDigitsAfterE`: tracks whether the current required digit group is non-empty. It resets to `false` upon reading `'e'` or `'E'` and becomes `true` upon reading any digit.

Signs (`'+'` or `'-'`) are legal exclusively at index `0` or immediately after `'e'` or `'E'`. Any character outside digits, `'.'`, `'e'`/`'E'`, and `'+'`/`'-'` triggers immediate rejection. Once the scan finishes, returning `hasNum && hasDigitsAfterE` confirms that at least one digit appeared in the significand and, if an exponent marker was seen, at least one digit followed it.

<div class="callout keyidea">
<span class="label">Key idea</span>

Factoring the number-validation DFA into four boolean flags (`hasNum`, `hasDot`, `hasE`, `hasDigitsAfterE`) collapses all legal prefix transitions into $O(1)$ per-character checks while enforcing the acceptance condition `hasNum && hasDigitsAfterE` at end-of-string.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Resetting `hasDigitsAfterE = false` immediately when encountering `'e'` or `'E'` is essential. Without this reset, strings with dangling exponents such as `"1e"` or `"2e+"` retain `hasNum == true` from the mantissa and are falsely accepted.

</div>

Tracing `s = "-12.3e+4"` step by step shows how the four state flags evolve across every character class:

| Index `i` | Char `c` | Guard Check | `hasNum` | `hasDot` | `hasE` | `hasDigitsAfterE` | Status |
|---|---|---|---|---|---|---|---|
| `0` | `'-'` | `i == 0` (valid leading sign) | `false` | `false` | `false` | `false` | Continue |
| `1` | `'1'` | Digit | `true` | `false` | `false` | `true` | Continue |
| `2` | `'2'` | Digit | `true` | `false` | `false` | `true` | Continue |
| `3` | `'.'` | `!hasDot && !hasE` | `true` | `true` | `false` | `true` | Continue |
| `4` | `'3'` | Digit | `true` | `true` | `false` | `true` | Continue |
| `5` | `'e'` | `!hasE && hasNum` (reset after-E) | `true` | `true` | `true` | `false` | Continue |
| `6` | `'+'` | `str[5] == 'e'` (valid exp sign) | `true` | `true` | `true` | `false` | Continue |
| `7` | `'4'` | Digit | `true` | `true` | `true` | `true` | Accept (`true && true`) |

<figure>
<img src="../figures/ch09_valid_number_trace.svg" alt="Valid Number DFA State Transition Trace"/>
</figure>

```kotlin
var (hasNum, hasDot, hasE, hasDigitsAfterE) = listOf(false, false, false, false)
val str = s.trim()

for (i in str.indices) {
    val c = str[i]

    when {
        c.isDigit() -> { hasNum = true; hasDigitsAfterE = true }
        c == '.' -> {
            if (hasDot || hasE) return false
            hasDot = true
        }
        c == 'e' || c == 'E' -> {
            if (hasE || !hasNum) return false
            hasE = true
            hasDigitsAfterE = false
        }
        c == '+' || c == '-' -> {
            if (i > 0 && str[i - 1] != 'e' && str[i - 1] != 'E') return false
        }
        else -> return false
    }
}
return hasNum && hasDigitsAfterE
```

## Approach 1: Single-Pass Flag Scan (Optimal)

```kotlin
class ValidNumber {
    /**
     * @param s input string
     * @return  true iff a valid number
     */
    fun isNumber(s: String): Boolean {
        var (hasNum, hasDot, hasE, hasDigitsAfterE) = listOf(false, false, false, false)

        val str = s.trim()
        for (i in str.indices) {
            val c = str[i]

            when {
                c.isDigit() -> {
                    hasNum = true
                    hasDigitsAfterE = true
                }
                c == '.' -> {
                    if (hasDot || hasE) return false
                    hasDot = true
                }
                c == 'e' || c == 'E' -> {
                    if (hasE || !hasNum) return false
                    hasE = true
                    hasDigitsAfterE = false
                }
                c == '+' || c == '-' -> {
                    if (i > 0 && str[i - 1] != 'e' && str[i - 1] != 'E') return false
                }
                else -> return false
            }
        }
        return hasNum && hasDigitsAfterE
    }
}
```

```java
public class ValidNumber {
    /**
     * @param s input string
     * @return  true iff a valid number
     */
    public boolean isNumber(String s) {
        boolean hasNum = false, hasDot = false, hasE = false, digitsAfterE = false;
        s = s.trim();

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);

            if (Character.isDigit(c)) {
                hasNum = true;
                digitsAfterE = true;
            } else if (c == '.') {
                if (hasDot || hasE) return false;
                hasDot = true;
            } else if (c == 'e' || c == 'E') {
                if (hasE || !hasNum) return false;
                hasE = true;
                digitsAfterE = false;
            } else if (c == '+' || c == '-') {
                if (i > 0 && s.charAt(i - 1) != 'e' && s.charAt(i - 1) != 'E') return false;
            } else {
                return false;
            }
        }

        return hasNum && digitsAfterE;
    }
}
```

```cpp
#include <string>
#include <cctype>

class ValidNumber {
public:
    /**
     * @param s input string
     * @return  true iff a valid number
     */
    bool isNumber(std::string s) {
        bool hasNum = false, hasDot = false, hasE = false, digitsAfterE = false;

        size_t start = s.find_first_not_of(' ');
        size_t end = s.find_last_not_of(' ');
        if (start == std::string::npos) return false;
        s = s.substr(start, end - start + 1);

        for (size_t i = 0; i < s.size(); i++) {
            char c = s[i];

            if (std::isdigit(c)) { hasNum = true; digitsAfterE = true; }
            else if (c == '.') {
                if (hasDot || hasE) return false;
                hasDot = true;
            }
            else if (c == 'e' || c == 'E') {
                if (hasE || !hasNum) return false;
                hasE = true;
                digitsAfterE = false;
            }
            else if (c == '+' || c == '-') {
                if (i > 0 && s[i - 1] != 'e' && s[i - 1] != 'E') return false;
            }
            else return false;
        }

        return hasNum && digitsAfterE;
    }
};
```

```python
def is_number(s: str) -> bool:
    """
    @param s: input string
    @return:  true iff a valid number
    """
    has_num = has_dot = has_e = digits_after_e = False
    s = s.strip()

    for i, c in enumerate(s):
        if c.isdigit():
            has_num = True
            digits_after_e = True
        elif c == ".":
            if has_dot or has_e:
                return False
            has_dot = True
        elif c in "eE":
            if has_e or not has_num:
                return False
            has_e = True
            digits_after_e = False
        elif c in "+-":
            if i > 0 and s[i - 1] not in "eE":
                return False
        else:
            return False

    return has_num and digits_after_e
```

```rust
impl Solution {
    /// @param s input string
    /// @return  true iff a valid number
    pub fn is_number(s: String) -> bool {
        let bytes = s.trim().as_bytes();
        let (mut has_num, mut has_dot, mut has_e, mut digits_after_e) =
            (false, false, false, false);

        for (i, &b) in bytes.iter().enumerate() {
            match b {
                b'0'..=b'9' => {
                    has_num = true;
                    digits_after_e = true;
                }
                b'.' => {
                    if has_dot || has_e {
                        return false;
                    }
                    has_dot = true;
                }
                b'e' | b'E' => {
                    if has_e || !has_num {
                        return false;
                    }
                    has_e = true;
                    digits_after_e = false;
                }
                b'+' | b'-' => {
                    if i > 0 && !matches!(bytes[i - 1], b'e' | b'E') {
                        return false;
                    }
                }
                _ => return false,
            }
        }
        has_num && digits_after_e
    }
}
```

## Dry Run

**Input:** `"2e10"`, `"1e"`, and `"."`.

```
"2e10": '2' -> hasNum=true, digitsAfterE=true; 'e' -> hasE=true, digitsAfterE=false;
        '1','0' -> digitsAfterE=true. Output: true.
"1e":   '1' -> hasNum=true, digitsAfterE=true; 'e' -> hasE=true, digitsAfterE=false.
        End of string: digitsAfterE is false -> Output: false.
".":    '.' -> hasDot=true. End of string: hasNum is false -> Output: false.
```

## Complexity

Let $n$ denote the length of `s`.

**Time.** One linear scan inspects each of the $n$ characters at most once and performs $O(1)$ boolean flag checks per character:

$$
T(n) = O(n)
$$

Every branch in the loop either updates constant-size flags or returns `false` immediately.

**Space.** The scanner maintains four boolean flags (`hasNum`, `hasDot`, `hasE`, `hasDigitsAfterE`) plus the loop index:

$$
S(n) = O(1)
$$

No data structure grows with the input length (when trimming is handled via boundary indices rather than copying).

## Variants and Follow-Ups

- **String to Integer (atoi)** ([9.14](string-to-integer-atoi.md)): Parses a signed integer prefix with overflow clamping rather than validating a full floating-point grammar.
- **Role of `hasDigitsAfterE`:** Resetting `hasDigitsAfterE` when an exponent marker is consumed rejects incomplete exponents such as `"1e"` or `"1e+"`, while remaining `true` whenever no exponent is present and at least one digit has been seen.
