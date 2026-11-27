# 8.10 Basic Calculator II

> **Source:** [`src/main/kotlin/math/stack/BasicCalculator_II.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/stack/BasicCalculator_II.kt) (+ `BasicCalculator_II_ShortCode.kt`, the compressed form below)
> **Pattern:** single-pass with a pending term · **Core page**

## The Problem

Evaluate a valid arithmetic expression string `s` containing non-negative integers, `+`, `-`, `*`, `/` (truncating integer division toward zero), and spaces, with **no parentheses** and standard operator precedence.

- Constraints: $1 \le n \le 3 \times 10^5$; the expression is valid and all intermediate results fit in a 32-bit signed integer.

## Examples

```
Input:  s = "3+2*2"
Output: 7
Explanation: Multiplication has higher precedence than addition, so 2 * 2 = 4 is
  evaluated first, followed by 3 + 4 = 7.

Input:  s = " 3/2 "
Output: 1
Explanation: Spaces are ignored and integer division truncates toward zero, so
  3 / 2 = 1.

Input:  s = " 3+5 / 2"
Output: 5
Explanation: Division precedes addition, giving 5 / 2 = 2 (truncated toward zero),
  then 3 + 2 = 5.
```

<figure>
<img src="../figures/ch08_basic_calculator_ii.svg" alt="Basic Calculator II diagram"/>
</figure>

## Intuition: Defer `+`/`-` Terms and Fold `*`/`/` Into the Pending Term

Evaluating left to right without deferring additive terms breaks standard arithmetic precedence: on `"3+2*2"`, adding `3 + 2 = 5` before reading `*` produces `10` instead of `7`. Conversely, performing two separate passes (first reducing `*` and `/` into a new token array, then summing `+` and `-`) allocates $O(n)$ intermediate storage even though only the single most recent multiplicative term can ever be modified by an incoming `*` or `/`.

Without parentheses, the expression decomposes into a sum of signed multiplicative terms. The single-pass state therefore requires only three variables:

- `lastNumber`: the pending term currently being accumulated (`+` and `-` commit the previous term into `result` and start a new one; `*` and `/` fold directly into `lastNumber`);
- `result`: the running sum of all completed additive terms;
- `operator`: the pending operator applied once the next integer finishes scanning.

```
scan digits into currentNumber
on a non-digit (excluding spaces) or the last character:
    apply `operator`:
        '+' -> result += lastNumber; lastNumber = currentNumber
        '-' -> result += lastNumber; lastNumber = -currentNumber
        '*' -> lastNumber *= currentNumber
        '/' -> lastNumber /= currentNumber
    operator = char; currentNumber = 0
return result + lastNumber
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Because only the single most recently pushed term on a signed-term stack is ever updated by `*` or `/`, replacing the stack with a scalar `lastNumber` and a running accumulator `result` preserves exact operator precedence in $O(n)$ time and $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two boundary conditions require care: first, trailing spaces mean the last character might be `' '`, yet the final operand must still be flushed when `i == s.lastIndex`; second, when `s` ends in a digit, the flush branch must execute *after* accumulating that final digit rather than inside an `else` branch that skips flushing on the last index.

</div>

Tracing `s = "3+2*2"` illustrates how `lastNumber` defers addition until `*` folds into `2`:

| Index `i` | `char` | `currentNumber` | Triggered `operator` | `result` | `lastNumber` | Next `operator` |
|---|---|---|---|---|---|---|
| 0 | `'3'` | `3` | None | `0` | `0` | `'+'` |
| 1 | `'+'` | `3 -> 0` | `'+'`: `res += 0`, `last = 3` | `0` | `3` | `'+'` |
| 2 | `'2'` | `2` | None | `0` | `3` | `'+'` |
| 3 | `'*'` | `2 -> 0` | `'+'`: `res += 3`, `last = 2` | `3` | `2` | `'*'` |
| 4 | `'2'` | `2` | `i == lastIndex`, `'*'`: `last = 2 * 2 = 4` | `3` | `4` | `'2'` |

At termination, `result + lastNumber = 3 + 4 = 7`.

## Approach 1: Stack of Signed Terms

Push each integer with its effective sign (negating for `-`, and multiplying or dividing the stack top for `*` or `/`), then sum all stack elements. This approach runs in $O(n)$ time and $O(n)$ space.

## Approach 2: Single-Pass Pending Term (Repository Short Form, Optimal)

```kotlin
class BasicCalculator_II_ShortCode {
    /**
     * @param s expression with + - * / (no parentheses)
     * @return  the evaluated value
     */
    fun calculate(s: String): Int {
        var (currentNumber, result, lastNumber) = listOf(0, 0, 0)
        var operator = '+'

        s.forEachIndexed { i, char ->
            when {
                char.isDigit() -> currentNumber = currentNumber * 10 + (char - '0')

                // A non-digit (and not a space), or the last character: flush the term
                !char.isDigit() && char != ' ' || i == s.lastIndex -> {
                    when (operator) {
                        '+' -> { result += lastNumber; lastNumber = currentNumber }
                        '-' -> { result += lastNumber; lastNumber = -currentNumber }
                        '*' -> lastNumber *= currentNumber
                        '/' -> lastNumber /= currentNumber
                    }
                    operator = char
                    currentNumber = 0
                }
            }
        }
        return result + lastNumber
    }
}
```

```java
public class BasicCalculatorII {
    /**
     * @param s expression with + - * / (no parentheses)
     * @return  the evaluated value
     */
    public int calculate(String s) {
        int current = 0, result = 0, last = 0;
        char op = '+';

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (Character.isDigit(c)) {
                current = current * 10 + (c - '0');
            }
            if ((!Character.isDigit(c) && c != ' ') || i == s.length() - 1) {
                switch (op) {
                    case '+': result += last; last = current; break;
                    case '-': result += last; last = -current; break;
                    case '*': last *= current; break;
                    case '/': last /= current; break;
                }
                op = c;
                current = 0;
            }
        }

        return result + last;
    }
}
```

```cpp
#include <string>

class BasicCalculatorII {
public:
    /**
     * @param s expression with + - * / (no parentheses)
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        int current = 0, result = 0, last = 0;
        char op = '+';

        for (int i = 0; i < (int)s.size(); i++) {
            char c = s[i];
            if (std::isdigit(c)) current = current * 10 + (c - '0');
            if ((!std::isdigit(c) && c != ' ') || i == (int)s.size() - 1) {
                switch (op) {
                    case '+': result += last; last = current; break;
                    case '-': result += last; last = -current; break;
                    case '*': last *= current; break;
                    case '/': last /= current; break;
                }
                op = c;
                current = 0;
            }
        }

        return result + last;
    }
};
```

```python
def calculate(s: str) -> int:
    """
    @param s: expression with + - * / (no parentheses)
    @return:  the evaluated value
    """
    current = result = last = 0
    op = "+"

    for i, c in enumerate(s):
        if c.isdigit():
            current = current * 10 + int(c)

        if (not c.isdigit() and c != " ") or i == len(s) - 1:
            if op == "+":
                result += last
                last = current
            elif op == "-":
                result += last
                last = -current
            elif op == "*":
                last *= current
            else:
                last = int(last / current)      # int() truncates toward zero
            op = c
            current = 0

    return result + last
```

```rust
impl Solution {
    /// @param s expression with + - * / (no parentheses)
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        let bytes = s.as_bytes();
        let (mut current, mut result, mut last) = (0i64, 0i64, 0i64);
        let mut op = b'+';

        for (i, &b) in bytes.iter().enumerate() {
            if b.is_ascii_digit() {
                current = current * 10 + (b - b'0') as i64;
            }
            if (!b.is_ascii_digit() && b != b' ') || i == bytes.len() - 1 {
                match op {
                    b'+' => { result += last; last = current; }
                    b'-' => { result += last; last = -current; }
                    b'*' => last *= current,
                    b'/' => last /= current, // Rust integer division truncates toward zero
                    _ => {}
                }
                op = b;
                current = 0;
            }
        }
        (result + last) as i32
    }
}
```

## Dry Run

**Input:** `s = "3+2*2"`.

```
current=0, result=0, last=0, op='+'
i=0 '3': current = 3.
i=1 '+': flush -> '+' : result += 0 (0); last = 3.  op='+', current=0.
i=2 '2': current = 2.
i=3 '*': flush -> '+': result += 3 (3); last = 2.  op='*', current=0.
i=4 '2': current = 2.
i=4 (last char '2'): flush -> '*': last *= 2 -> last = 4.  op='2' (irrelevant), current=0.

Output: result + last = 3 + 4 = 7 ✓
```

Operator precedence follows directly from the state transitions: `2 * 2` folds into `lastNumber` (`4`) before any subsequent `+` commits it, yielding `result + last = 3 + 4 = 7`. Evaluating strictly left-to-right without deferral would produce `(3 + 2) * 2 = 10`. Similarly, for `"3+5/2"`, the `/` folds `5 / 2 = 2` into `last`, producing `3 + 2 = 5`.

## Complexity

**Time.** The algorithm makes a single pass over the string:

$$
T(n) = O(n)
$$

**Space.** Only a fixed number of scalar variables are maintained:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Evaluate Reverse Polish Notation** ([8.6](evaluate-reverse-polish-notation.md)): the postfix counterpart, using term accumulation without operator precedence rules.
- **Basic Calculator I and III** (`math/stack/BasicCalculator.kt`, `BasicCalculator_III.kt`): adding parentheses introduces a recursion or stack layer on top of this evaluation model.
- **Interview follow-up:** "Why does the function return `result + lastNumber` rather than `result`?" Each `+` or `-` commits the *previous* term into `result` and assigns the new term to `lastNumber`. When the loop terminates, the final term still resides in `lastNumber`, so the trailing addition commits it. The `|| i == lastIndex` guard ensures the last operator executes on the final character.
