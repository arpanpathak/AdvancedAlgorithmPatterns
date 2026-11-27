# 8.11 Basic Calculator

> **Source:** [`src/main/kotlin/math/stack/BasicCalculator.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/stack/BasicCalculator.kt) (+ `BasicCalculator_I.kt`)
> **Pattern:** infix-to-postfix or sign stack · **Core page**

## The Problem

Given a valid arithmetic expression string `s` consisting of non-negative integers, `+`, `-` (both binary subtraction and unary negation, as in `"-1"` or `"-(2 + 3)"`), balanced parentheses `(` and `)`, and optional whitespace, evaluate the expression and return its integer value. Multiplication and division do not appear in `s`.

- Constraints: $1 \le n \le 3 \times 10^5$; the expression is guaranteed to be valid and all intermediate and final values fit in a 32-bit signed integer.

## Examples

```
Input:  s = "1 + 1"
Output: 2
Explanation: Spaces are ignored and 1 + 1 evaluates to 2.

Input:  s = " 2-1 + 2 "
Output: 3
Explanation: Evaluating left to right gives (2 - 1) + 2 = 1 + 2 = 3.

Input:  s = "(1+(4+5+2)-3)+(6+8)"
Output: 23
Explanation: Inner group (4 + 5 + 2) = 11; first outer group (1 + 11 - 3) = 9;
  second outer group (6 + 8) = 14; total = 9 + 14 = 23.
```

<figure>
<img src="../figures/ch08_basic_calculator.svg" alt="Basic Calculator diagram"/>
</figure>

## Intuition: Parentheses Form a Stack of Signs

Consider `s = "1-(2-3)"`. Distributing the minus sign across the parentheses rewrites the expression as `1 - 2 + 3 = 2`: the leading `'-'` before `'('` flips every inner sign (`+2` becomes `-2` and `-3` becomes `+3`). Without `*` and `/`, every integer in the expression contributes either `+num` or `-num` to the final sum, so no partial sub-expression values need to be buffered. Repeatedly locating and rewriting innermost parenthesized substrings takes $O(n^2)$ time on deeply nested expressions of length $n$ such as `"-(1-(2-(3-...)))"`.

Because parentheses only flip or preserve the sign applied to all terms inside them (`-(a - b) = -a + b`), a **sign stack** initialized to `[+1]` tracks the effective enclosing sign in $\{-1, +1\}$ at the current nesting depth. Addition preserves `signStack.top`, subtraction negates `signStack.top`, `'('` pushes the active `sign` onto the stack as the new enclosing context, and `')'` pops it:

```
stack of signs, initialized to [1], currentSign = 1
'('   -> push currentSign
')'   -> pop
'+'   -> currentSign = stack.top
'-'   -> currentSign = -stack.top
digit -> result += currentSign * number
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Because addition and subtraction distribute over parentheses by multiplying signs in $\{-1, +1\}$, a stack of enclosing context signs collapses arbitrary parenthesis nesting into a single $O(n)$ linear accumulation.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Unary minus immediately after `'('` or at the start of the string (such as `"-(2+3)"` or `"-1+2"`) works automatically because `number` starts at `0`, so encountering `'-'` adds `sign * 0 = 0` and flips `sign` to `-stack.peek()`. However, the final number after the loop ends is never followed by an operator, so the return statement must explicitly flush `result + sign * number`.

</div>

Tracing `s = "1-(2-3)"` shows how the sign stack distributes `-1` across the inner subtraction:

| Index | Char | `number` | `sign` | `signStack` (top right) | `result` |
|---|---|---|---|---|---|
| 0 | `'1'` | `1` | `+1` | `[+1]` | `0` |
| 1 | `'-'` | `0` | `-1` | `[+1]` | `1` |
| 2 | `'('` | `0` | `-1` | `[+1, -1]` | `1` |
| 3 | `'2'` | `2` | `-1` | `[+1, -1]` | `1` |
| 4 | `'-'` | `0` | `+1` (`-(-1)`) | `[+1, -1]` | `-1` |
| 5 | `'3'` | `3` | `+1` | `[+1, -1]` | `-1` |
| 6 | `')'` | `3` | `+1` | `[+1]` | `-1` |
| End | Flush | `3` | `+1` | `[+1]` | `-1 + (+1)*3 = 2` |

The repository also includes an infix-to-postfix conversion variant evaluated via [8.6](evaluate-reverse-polish-notation.md), which enforces the same precedence with additional parser machinery.

## Approach 1: Sign Stack (Optimal)

```kotlin
class BasicCalculator {
    /**
     * @param s expression with + - ( ) and spaces
     * @return  the evaluated value
     */
    fun calculate(s: String): Int {
        var result = 0
        var number = 0
        var sign = 1
        val signStack = java.util.ArrayDeque<Int>().apply { push(1) }

        for (c in s) {
            when {
                c.isDigit() -> number = number * 10 + (c - '0')

                c == '+' -> {
                    result += sign * number
                    number = 0
                    sign = signStack.peek()
                }
                c == '-' -> {
                    result += sign * number
                    number = 0
                    sign = -signStack.peek()
                }
                c == '(' -> signStack.push(sign)
                c == ')' -> signStack.pop()
            }
        }
        return result + sign * number
    }
}
```

```java
import java.util.*;

public class BasicCalculator {
    /**
     * @param s expression with + - ( ) and spaces
     * @return  the evaluated value
     */
    public int calculate(String s) {
        int result = 0, number = 0, sign = 1;
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(1);

        for (char c : s.toCharArray()) {
            if (Character.isDigit(c)) {
                number = number * 10 + (c - '0');
            } else if (c == '+') {
                result += sign * number;
                number = 0;
                sign = stack.peek();
            } else if (c == '-') {
                result += sign * number;
                number = 0;
                sign = -stack.peek();
            } else if (c == '(') {
                stack.push(sign);
            } else if (c == ')') {
                stack.pop();
            }
        }

        return result + sign * number;
    }
}
```

```cpp
#include <string>
#include <stack>

class BasicCalculator {
public:
    /**
     * @param s expression with + - ( ) and spaces
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        int result = 0, number = 0, sign = 1;
        std::stack<int> signs;
        signs.push(1);

        for (char c : s) {
            if (std::isdigit(c)) {
                number = number * 10 + (c - '0');
            } else if (c == '+') {
                result += sign * number;
                number = 0;
                sign = signs.top();
            } else if (c == '-') {
                result += sign * number;
                number = 0;
                sign = -signs.top();
            } else if (c == '(') {
                signs.push(sign);
            } else if (c == ')') {
                signs.pop();
            }
        }

        return result + sign * number;
    }
};
```

```python
def calculate(s: str) -> int:
    """
    @param s: expression with + - ( ) and spaces
    @return:  the evaluated value
    """
    result = 0
    number = 0
    sign = 1
    signs = [1]

    for c in s:
        if c.isdigit():
            number = number * 10 + int(c)
        elif c == "+":
            result += sign * number
            number = 0
            sign = signs[-1]
        elif c == "-":
            result += sign * number
            number = 0
            sign = -signs[-1]
        elif c == "(":
            signs.append(sign)
        elif c == ")":
            signs.pop()

    return result + sign * number
```

```rust
impl Solution {
    /// @param s expression with + - ( ) and spaces
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        let mut result: i64 = 0;
        let mut number: i64 = 0;
        let mut sign: i64 = 1;
        let mut signs: Vec<i64> = vec![1];

        for c in s.chars() {
            match c {
                '0'..='9' => number = number * 10 + (c as i64 - '0' as i64),
                '+' => {
                    result += sign * number;
                    number = 0;
                    sign = signs.last().map_or(1, |&v| v);
                }
                '-' => {
                    result += sign * number;
                    number = 0;
                    sign = -signs.last().map_or(1, |&v| v);
                }
                '(' => signs.push(sign),
                ')' => { signs.pop(); }
                _ => {}
            }
        }
        (result + sign * number) as i32
    }
}
```

## Dry Run

**Input:** `s = "(1+(4+5+2)-3)+(6+8)"`.

```
signs=[1], sign=1, result=0, number=0
'(':  push sign -> signs=[1,1]
'1':  number=1.  '+': result += 1*1 = 1,  number=0, sign=1
'(':  push sign -> signs=[1,1,1]
'4':  number=4.  '+': result += 1*4 = 5,  number=0, sign=1
'5':  number=5.  '+': result += 1*5 = 10, number=0, sign=1
'2':  number=2.  ')': pop -> signs=[1,1]  (number=2 remains pending)
'-':  result += 1*2 = 12, number=0, sign=-1
'3':  number=3.  ')': pop -> signs=[1]    (number=3 remains pending)
'+':  result += (-1)*3 = 9, number=0, sign=1
'(':  push sign -> signs=[1,1]
'6':  number=6.  '+': result += 1*6 = 15, number=0, sign=1
'8':  number=8.  ')': pop -> signs=[1]    (number=8 remains pending)

Final: result + sign*number = 15 + 1*8 = 23 ✓
```

Each `+` or `-` flushes the pending `number` into `result` and updates `sign` relative to the top of the sign stack. Opening parentheses save the current effective sign, and closing parentheses restore the enclosing sign context without altering `sign` until the next operator arrives. The final `result + sign * number` flushes the last pending operand. Because parentheses alter only the sign distribution, the entire evaluation reduces to a single left-to-right sum of signed terms.

## Complexity

**Time.** The algorithm scans the input string in one pass:

$$
T(n) = O(n)
$$

**Space.** The sign stack stores at most $d$ entries, where $d$ is the maximum parenthesis nesting depth:

$$
S(n) = O(d)
$$

## Variants and Follow-Ups

- **Basic Calculator II** ([8.10](basic-calculator-ii.md)): omits parentheses and introduces `*` and `/` via a pending-term accumulator.
- **Basic Calculator III** ([8.12](basic-calculator-iii.md)): combines parentheses with `*` and `/` through recursive descent.
- **Interview follow-up:** "Why does the sign stack store only signs rather than intermediate values?" Within addition and subtraction, only the sign context changes across a parenthesis boundary: `-(...)` negates every term inside, whereas `+(...)` leaves every term unchanged. Pushing the current effective `sign` on `(` and popping on `)` captures the complete nested state without storing partial sums.
