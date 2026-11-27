# 9.14 String To Integer (atoi)

> **Source:** [`src/main/kotlin/math/StringtoIntegerAtoi.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/StringtoIntegerAtoi.kt)
> **Pattern:** scanner with overflow guards · **Core page**

## The Problem

Parse a string `s` into a 32-bit signed integer according to the following rules: discard leading spaces, read an optional `'+'` or `'-'` sign, accumulate consecutive decimal digits until the first non-digit character, and clamp any out-of-range result to $[-2^{31}, 2^{31} - 1]$.

- Constraints: $1 \le n \le 200$; printable ASCII characters.

## Examples

```
Input:  s = "   -42"
Output: -42
Explanation: Skip the 3 leading spaces, read sign '-', then parse digits "42" -> -42.
```

```
Input:  s = "4193 with words"
Output: 4193
Explanation: No leading spaces or sign; read digits "4193" and stop at the first non-digit character ' '.
```

```
Input:  s = "words and 987"
Output: 0
Explanation: After skipping 0 leading spaces, the first non-space character is 'w' (not a sign or digit),
             so no digits are read and the result is 0.
```

```
Input:  s = "-91283472332"
Output: -2147483648
Explanation: The parsed value -91283472332 is below the 32-bit signed minimum -2^31 (-2147483648),
             so it is clamped to -2147483648.
```

<figure>
<img src="../figures/ch09_string_to_integer_atoi.svg" alt="String To Integer (atoi) diagram"/>
</figure>

## Intuition: Four Sequential Phases with an Overflow Pre-Check

Trace a single cursor `i` across the examples `"   -42"`, `"4193 with words"`, and `"-91283472332"`. On `"   -42"`, the cursor passes through three one-way gates: skipping the three leading spaces, recording `sign = -1` at `'-'`, and folding digits into `number` (`0 -> 4 -> 42`) to return `-42`. On `"4193 with words"`, the first non-digit `' '` closes the digit gate immediately, returning `4193`. On `"-91283472332"`, after nine digits `number` holds `912834723`; before multiplying by `10`, the cursor compares `912834723` against `214748364` (`INT_MAX / 10`), detects that the next step would exceed 32 bits, and immediately returns `-2147483648` without overflowing.

A direct baseline either delegates parsing to a regular expression engine (incurring compilation overhead while still requiring manual 32-bit range clamping) or accumulates digits directly via `number = number * 10 + digit` in a 32-bit signed integer and checks bounds afterward. Post-hoc checking fails because overflowing signed 32-bit arithmetic wraps in two's complement (in Kotlin and Java) or invokes undefined behavior (in C++), corrupting `number` before any comparison can detect the out-of-range value.

Instead, the parser proceeds through four strictly ordered finite-state phases: skip leading spaces, read an optional sign, accumulate digits, and clamp on overflow. The overflow guard inspects the non-negative accumulator *before* performing the multiplication:

```kotlin
while (i < s.length && s[i] == ' ') i++            // phase 1: spaces

if (i < s.length && s[i] in "+-") {                // phase 2: sign
    sign = if (s[i] == '-') -1 else 1
    i++
}

while (i < s.length && s[i].isDigit()) {           // phase 3: digits
    val digit = s[i] - '0'

    // phase 4: overflow pre-check
    if (number > Int.MAX_VALUE / 10 ||
        (number == Int.MAX_VALUE / 10 && digit > Int.MAX_VALUE % 10)) {
        return if (sign == 1) Int.MAX_VALUE else Int.MIN_VALUE
    }
    number = number * 10 + digit
    i++
}
return sign * number
```

**Why use a two-condition overflow pre-check?** Signed 32-bit integers span $[-2^{31}, 2^{31} - 1] = [-2147483648, 2147483647]$. Let `number` denote the non-negative magnitude accumulated so far and `digit` $\in \{0, \dots, 9\}$ denote the next decimal digit to append. Before evaluating `number * 10 + digit`, testing `number > Int.MAX_VALUE / 10` (`214748364`) or `(number == Int.MAX_VALUE / 10 && digit > 7)` guarantees that the updated magnitude never exceeds `Int.MAX_VALUE`, applying the same overflow-avoidance discipline introduced in [Chapter 1](../ch01-binary-search/pattern-primer.md). In the loop, the first condition catches any accumulator that would exceed `2147483647` after multiplying by `10` regardless of `digit`, while the second condition catches the exact boundary `214748364` whenever `digit > 7`, immediately returning `Int.MAX_VALUE` (if `sign == 1`) or `Int.MIN_VALUE` (if `sign == -1`). Notice that this exact threshold also handles negative clamping without a separate branch: when `sign == -1` and `number == 214748364`, a trailing digit `'8'` represents $-2147483648 = \text{INT\_MIN}$ and triggers the guard to return `Int.MIN_VALUE`, while `'9'` overflows and returns the same clamped `Int.MIN_VALUE`.

**Why terminate at the first non-digit?** The parsing grammar accepts digits only up to the first non-digit character. Trailing text after a valid prefix is ignored, whereas a leading non-digit yields `0`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Keeping the accumulator non-negative and checking $\text{number} > \lfloor \text{INT\_MAX} / 10 \rfloor$ or $(\text{number} = \lfloor \text{INT\_MAX} / 10 \rfloor \land \text{digit} > \text{INT\_MAX} \bmod 10)$ before computing `number * 10 + digit` prevents signed 32-bit overflow while handling both positive and negative clamping in $O(1)$ space without 64-bit integers.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Phase ordering is strict and non-repeatable. Leading spaces are skipped only before the optional sign, so `"- 42"` stops at the space and returns `0`. Similarly, at most one sign character is consumed, so `"+-12"` returns `0`, and leading zeros such as `"000-42"` enter the digit phase immediately, causing `'-'` to terminate parsing with `0`.

</div>

Tracing `s = "  -2147483649"` illustrates each phase transition and the exact step where the pre-multiplication guard fires:

| Step | Index `i` | Character `s[i]` | Phase | `sign` | `number` | Action |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0..1` | `' '`, `' '` | 1 (spaces) | `1` | `0` | Skip leading spaces; advance `i` to `2` |
| 2 | `2` | `'-'` | 2 (sign) | `-1` | `0` | Record negative sign; advance `i` to `3` |
| 3 | `3..11` | `'2'..'4'` | 3 (digits) | `-1` | `214748364` | Accumulate nine digits safely (`number <= 214748364`) |
| 4 | `12` | `'9'` | 4 (guard) | `-1` | `214748364` | `number == 214748364` and `digit (9) > 7` $\to$ return `INT_MIN` (`-2147483648`) |

## Approach 1: Regular Expression Matching

Matching `^\s*([+-]?\d+)` extracts the numeric prefix concisely, but regular expression engines add compilation and runtime overhead, and still require range clamping. A direct linear scanner is preferred in systems and interview settings.

## Approach 2: Four-Phase Scanner with Overflow Pre-Check (Optimal)

```kotlin
class StringtoIntegerAtoi {
    /**
     * @param s input string
     * @return  parsed integer (clamped)
     */
    fun myAtoi(s: String): Int {
        var sign = 1
        var number = 0
        var i = 0

        while (i < s.length && s[i] == ' ') i++

        if (i < s.length && s[i] in "+-") {
            sign = if (s[i] == '-') -1 else 1
            i++
        }

        while (i < s.length && s[i].isDigit()) {
            val digit = s[i] - '0'

            if (number > Int.MAX_VALUE / 10 ||
                (number == Int.MAX_VALUE / 10 && digit > Int.MAX_VALUE % 10)) {
                return if (sign == 1) Int.MAX_VALUE else Int.MIN_VALUE
            }
            number = number * 10 + digit
            i++
        }
        return sign * number
    }
}
```

```java
public class StringToIntegerAtoi {
    /**
     * @param s input string
     * @return  parsed integer (clamped)
     */
    public int myAtoi(String s) {
        int sign = 1, number = 0, i = 0;

        while (i < s.length() && s.charAt(i) == ' ') i++;

        if (i < s.length() && (s.charAt(i) == '+' || s.charAt(i) == '-')) {
            sign = s.charAt(i) == '-' ? -1 : 1;
            i++;
        }

        while (i < s.length() && Character.isDigit(s.charAt(i))) {
            int digit = s.charAt(i) - '0';

            if (number > Integer.MAX_VALUE / 10 ||
                (number == Integer.MAX_VALUE / 10 && digit > Integer.MAX_VALUE % 10)) {
                return sign == 1 ? Integer.MAX_VALUE : Integer.MIN_VALUE;
            }
            number = number * 10 + digit;
            i++;
        }

        return sign * number;
    }
}
```

```cpp
#include <string>
#include <climits>

class StringToIntegerAtoi {
public:
    /**
     * @param s input string
     * @return  parsed integer (clamped)
     */
    int myAtoi(std::string s) {
        int sign = 1, number = 0, i = 0;

        while (i < (int)s.size() && s[i] == ' ') i++;

        if (i < (int)s.size() && (s[i] == '+' || s[i] == '-')) {
            sign = s[i] == '-' ? -1 : 1;
            i++;
        }

        while (i < (int)s.size() && std::isdigit(s[i])) {
            int digit = s[i] - '0';

            if (number > INT_MAX / 10 ||
                (number == INT_MAX / 10 && digit > INT_MAX % 10)) {
                return sign == 1 ? INT_MAX : INT_MIN;
            }
            number = number * 10 + digit;
            i++;
        }

        return sign * number;
    }
};
```

```python
def my_atoi(s: str) -> int:
    """
    @param s: input string
    @return:  parsed integer (clamped)
    """
    INT_MAX, INT_MIN = 2**31 - 1, -(2**31)

    i, n = 0, len(s)

    while i < n and s[i] == " ":
        i += 1

    sign = 1
    if i < n and s[i] in "+-":
        sign = -1 if s[i] == "-" else 1
        i += 1

    number = 0

    while i < n and s[i].isdigit():
        digit = int(s[i])

        if number > INT_MAX // 10 or (number == INT_MAX // 10 and digit > INT_MAX % 10):
            return INT_MAX if sign == 1 else INT_MIN
        number = number * 10 + digit
        i += 1

    return sign * number
```

```rust
impl Solution {
    /// @param s input string
    /// @return  parsed integer (clamped)
    pub fn my_atoi(s: String) -> i32 {
        let bytes = s.as_bytes();
        let mut i = 0;

        while i < bytes.len() && bytes[i] == b' ' {
            i += 1;
        }

        let mut sign = 1;
        if i < bytes.len() && matches!(bytes[i], b'+' | b'-') {
            if bytes[i] == b'-' {
                sign = -1;
            }
            i += 1;
        }

        let mut number = 0i32;

        while i < bytes.len() && bytes[i].is_ascii_digit() {
            let digit = (bytes[i] - b'0') as i32;
            if number > i32::MAX / 10 || (number == i32::MAX / 10 && digit > i32::MAX % 10) {
                return if sign == 1 { i32::MAX } else { i32::MIN };
            }
            number = number * 10 + digit;
            i += 1;
        }
        sign * number
    }
}
```

## Dry Run

**Input:** `s = "  -91283472332"`.

```
spaces skipped: i=2.  sign: '-' -> sign=-1.  i=3.
digits:
  '9' -> number=9 (< 214748364)
  '1' -> number=91
  ...
  '3' -> number=912834723
  next digit '3': number (912834723) > INT_MAX / 10 (214748364) -> clamp
  return sign == 1 ? INT_MAX : INT_MIN = -2147483648 ✓
```

The accumulator grows safely through the first nine digits (`912834723`). Upon reading the tenth digit `'3'`, the condition `number > INT_MAX / 10` (`912834723 > 214748364`) holds, and the parser immediately returns `INT_MIN` (`-2147483648`). For `s = "4193 with words"`, the loop accumulates `4193`, encounters the space character, and returns `4193`.

## Complexity

Let $n$ be the length of the input string `s`.

**Time.** The scanner advances index `i` monotonically across the string in one pass:

$$
T(n) = O(n)
$$

Each of the three sequential phases (spaces, optional sign, and digits) only increments `i`, so every character is inspected at most once.

**Space.** Only scalar state variables (`sign`, `number`, `i`) are allocated:

$$
S(n) = O(1)
$$

No auxiliary buffers or substrings are created during scanning.

## Variants and Follow-Ups

- **Valid Number** (`string/ValidNumber.kt`): lexical validation of numeric syntax without conversion.
- **Add Strings** ([9.13](add-strings.md)): digit-by-digit arithmetic without converting to a fixed-width integer.
- **Interview follow-up:** *Why check `number > INT_MAX / 10` before multiplying?* Computing `number * 10 + digit` first overflows a 32-bit signed integer, wrapping the value (or invoking undefined behavior in C++), which renders any subsequent comparison unreliable. Checking the pre-multiplication state detects overflow before it occurs.
