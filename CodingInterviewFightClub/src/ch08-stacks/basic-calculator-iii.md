# 8.12 Basic Calculator III

> **Source:** [`src/main/kotlin/math/stack/BasicCalculator_III.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/stack/BasicCalculator_III.kt)
> **Pattern:** recursive descent with a shared index · **Core page**

## The Problem

Given a valid arithmetic expression string `s` consisting of non-negative integers, binary operators `+`, `-`, `*`, `/`, balanced parentheses `(` and `)`, and optional whitespace, evaluate the expression and return its integer value. Standard operator precedence applies (`*` and `/` bind tighter than `+` and `-`, evaluated left to right within each precedence level), parenthesized sub-expressions are evaluated before enclosing operators, and integer division truncates toward zero.

- Constraints: $1 \le n \le 10^5$; the expression is guaranteed to be valid, contains no division by zero, and all intermediate and final values fit in a 32-bit signed integer.

## Examples

```
Input:  s = "2*(5+5*2)/3+(6/2+8)"
Output: 21
Explanation:
  First parenthesized group: 5 + (5 * 2) = 5 + 10 = 15.
  Left term: (2 * 15) / 3 = 30 / 3 = 10.
  Second parenthesized group: (6 / 2) + 8 = 3 + 8 = 11.
  Total: 10 + 11 = 21.

Input:  s = " 3+5 / 2 "
Output: 5
Explanation: Spaces are ignored and division precedes addition: 5 / 2 = 2
  (truncated toward zero), then 3 + 2 = 5.
```

<figure>
<img src="../figures/ch08_basic_calculator_iii.svg" alt="Basic Calculator III diagram"/>
</figure>

## Intuition: `(` Invokes a Recursive Call and `)` Returns

Consider `s = "2*(5+5*2)/3+(6/2+8)"`. Evaluating the first parenthesized group `(5+5*2)` yields the single integer `15`, and evaluating `(6/2+8)` yields `11`; from the outer expression's perspective, the entire input behaves identically to `2 * 15 / 3 + 11 = 21`. Combining all four operators (`+`, `-`, `*`, `/`) with nested parentheses breaks the sign-stack shortcut from [8.11](basic-calculator.md), because multiplication and division cannot distribute across outer signs without evaluating sub-expressions first. Scanning ahead to find the matching `')'` for each `'('` and slicing substrings also degrades to $O(n^2)$ time on nested expressions of length $n$ such as `"((((1+2))))"`.

The pending-term accumulator from [8.10](basic-calculator-ii.md) handles `*` and `/` precedence at a single nesting level, while recursive descent handles parentheses: when the scan encounters `'('`, a recursive call evaluates the parenthesized sub-expression and returns its integer value into `num`; when it encounters `')'`, the current call breaks out of its loop, flushes its final pending term, and returns the sum of its local stack:

```kotlin
var index = 0

fun evaluate(): Int {
    val stack = ArrayDeque<Int>()
    var num = 0
    var op = '+'

    while (index < s.length) {
        val c = s[index++]

        when {
            c.isDigit() -> num = num * 10 + (c - '0')
            c == '(' -> num = evaluate()          // the sub-expression's value
            c == ')' -> break                     // return to the caller
            c != ' ' -> {
                when (op) {
                    '+' -> stack.addLast(num)
                    '-' -> stack.addLast(-num)
                    '*' -> stack.addLast(stack.removeLast() * num)
                    '/' -> stack.addLast(stack.removeLast() / num)
                }
                op = c
                num = 0
            }
        }
    }

    // flush the pending term, sum the stack (like 8.10's result + lastNumber)
    return stack.sum()  // (in the repo: the accumulated stack value)
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Syntactically, every parenthesized sub-expression reduces to a single operand (`num = evaluate()`). Combining local signed-term folding for `*`/`/` with recursive call frames for `(...)` and a single shared cursor `index` evaluates arbitrary precedence and nesting in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The loop exits on `')'` or end-of-string *before* folding the final `num` under the pending `op`. Every frame must perform one final flush of `(op, num)` into its local stack before summing and returning; omitting that post-loop flush drops the last operand of every parenthesized group and of the entire expression.

</div>

Tracing `s = "2*(5+5*2)/3+(6/2+8)"` across the outer and inner recursive frames:

| Frame | Sub-expression | Local Stack Transitions | Returned Value |
|---|---|---|---|
| Frame 1 (nested) | `5+5*2` | `[5]` -> `[5, 5]` -> `[5, 10]` | `15` |
| Outer (before `+`) | `2 * 15 / 3` | `[2]` -> `[30]` -> `[10]` | Deferred `[10]` |
| Frame 2 (nested) | `6/2+8` | `[6]` -> `[3]` -> `[3, 8]` | `11` |
| Outer (final) | `10 + 11` | `[10, 11]` -> sum | `21` |

<figure>
<img src="../figures/ch08_basic_calculator_iii_trace.svg" alt="Basic Calculator III Recursive Frames and Operator Precedence"/>
</figure>

A single shared cursor `index` carries the scan position across all stack frames without re-scanning consumed characters, mirroring the shared-index pattern used in binary tree deserialization ([5.6](../ch05-trees/serialize-and-deserialize-binary-tree.md)) and [8.8](decode-string.md).

## Approach 1: Two-Stack Shunting Yard

Maintaining separate operator and operand stacks with explicit precedence comparison solves the problem in $O(n)$ time, though with more state transitions than recursive descent.

## Approach 2: Recursive Descent (Repository Version, Optimal)

```kotlin
class BasicCalculator_III {
    private var index = 0

    /**
     * @param s expression with + - * / ( ) and spaces
     * @return  the evaluated value
     */
    fun calculate(s: String): Int {
        index = 0
        return evaluate(s)
    }

    private fun evaluate(s: String): Int {
        val stack = ArrayDeque<Int>()
        var num = 0
        var op = '+'

        while (index < s.length) {
            val c = s[index++]

            when {
                c.isDigit() -> num = num * 10 + (c - '0')
                c == '(' -> num = evaluate(s)     // sub-expression -> a term
                c == ')' -> break                 // done with this level
                c != ' ' -> {
                    when (op) {
                        '+' -> stack.addLast(num)
                        '-' -> stack.addLast(-num)
                        '*' -> stack.addLast(stack.removeLast() * num)
                        '/' -> stack.addLast(stack.removeLast() / num)
                    }
                    op = c
                    num = 0
                }
            }
        }

        // The pending term follows the last operator (8.10's result + lastNumber)
        return when (op) {
            '+' -> stack.sum() + num
            '-' -> stack.sum() - num
            '*' -> stack.sum() * num
            else -> stack.sum() / num
        }
    }
}
```

```java
public class BasicCalculatorIII {
    private int index = 0;

    /**
     * @param s expression with + - * / ( ) and spaces
     * @return  the evaluated value
     */
    public int calculate(String s) {
        index = 0;
        return evaluate(s);
    }

    private int evaluate(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        int num = 0;
        char op = '+';

        while (index < s.length()) {
            char c = s.charAt(index++);

            if (Character.isDigit(c)) {
                num = num * 10 + (c - '0');
            } else if (c == '(') {
                num = evaluate(s);                 // sub-expression -> a term
            } else if (c == ')') {
                break;                             // done with this level
            } else if (c != ' ') {
                switch (op) {
                    case '+': stack.push(num); break;
                    case '-': stack.push(-num); break;
                    case '*': stack.push(stack.pop() * num); break;
                    case '/': stack.push(stack.pop() / num); break;
                }
                op = c;
                num = 0;
            }
        }

        int result = 0;
        switch (op) {
            case '+': while (!stack.isEmpty()) result += stack.pop(); result += num; break;
            case '-': while (!stack.isEmpty()) result += stack.pop(); result -= num; break;
            case '*': result = 1; while (!stack.isEmpty()) result *= stack.pop(); result *= num; break;
            default:  while (!stack.isEmpty()) result += stack.pop(); result /= num;
        }

        return result;
    }
}
```

```cpp
#include <string>
#include <stack>

class BasicCalculatorIII {
    int index = 0;

    int evaluate(const std::string& s) {
        std::stack<int> stack;
        int num = 0;
        char op = '+';

        while (index < (int)s.size()) {
            char c = s[index++];

            if (std::isdigit(c)) {
                num = num * 10 + (c - '0');
            } else if (c == '(') {
                num = evaluate(s);                 // sub-expression -> a term
            } else if (c == ')') {
                break;                             // done with this level
            } else if (c != ' ') {
                switch (op) {
                    case '+': stack.push(num); break;
                    case '-': stack.push(-num); break;
                    case '*': { int t = stack.top(); stack.pop(); stack.push(t * num); break; }
                    case '/': { int t = stack.top(); stack.pop(); stack.push(t / num); break; }
                }
                op = c;
                num = 0;
            }
        }

        int result = 0;
        if (op == '*') result = 1;
        while (!stack.empty()) { result += stack.top(); stack.pop(); }

        switch (op) {
            case '+': return result + num;
            case '-': return result - num;
            case '*': return result * num;
            default:  return result / num;
        }
    }

public:
    /**
     * @param s expression with + - * / ( ) and spaces
     * @return  the evaluated value
     */
    int calculate(std::string s) {
        index = 0;
        return evaluate(s);
    }
};
```

```python
def calculate(s: str) -> int:
    """
    @param s: expression with + - * / ( ) and spaces
    @return:  the evaluated value
    """
    index = 0

    def evaluate() -> int:
        nonlocal index
        stack = []
        num = 0
        op = "+"

        while index < len(s):
            c = s[index]
            index += 1

            if c.isdigit():
                num = num * 10 + int(c)
            elif c == "(":
                num = evaluate()            # sub-expression -> a term
            elif c == ")":
                break
            elif c != " ":
                if op == "+": stack.append(num)
                elif op == "-": stack.append(-num)
                elif op == "*": stack.append(stack.pop() * num)
                else: stack.append(int(stack.pop() / num))
                op = c
                num = 0

        # flush the pending term
        if op == "+": stack.append(num)
        elif op == "-": stack.append(-num)
        elif op == "*": stack.append(stack.pop() * num)
        else: stack.append(int(stack.pop() / num))

        return sum(stack)

    return evaluate()
```

```rust
impl Solution {
    /// @param s expression with + - * / ( ) and spaces
    /// @return  the evaluated value
    pub fn calculate(s: String) -> i32 {
        fn apply(stack: &mut Vec<i64>, op: u8, num: i64) {
            match op {
                b'+' => stack.push(num),
                b'-' => stack.push(-num),
                b'*' => if let Some(top) = stack.last_mut() { *top *= num; },
                b'/' => if let Some(top) = stack.last_mut() { *top /= num; },
                _ => {}
            }
        }

        fn evaluate(bytes: &[u8], index: &mut usize) -> i64 {
            let mut stack: Vec<i64> = Vec::new();
            let mut num: i64 = 0;
            let mut op = b'+';

            while *index < bytes.len() {
                let b = bytes[*index];
                *index += 1;

                match b {
                    b'0'..=b'9' => num = num * 10 + (b - b'0') as i64,
                    b'(' => num = evaluate(bytes, index), // sub-expression -> a term
                    b')' => break,
                    b' ' => {}
                    _ => {
                        apply(&mut stack, op, num);
                        op = b;
                        num = 0;
                    }
                }
            }
            apply(&mut stack, op, num);
            stack.iter().sum()
        }

        let mut index = 0;
        evaluate(s.as_bytes(), &mut index) as i32
    }
}
```

## Dry Run

**Input:** `s = "2*(5+5*2)/3+(6/2+8)"`.

```
evaluate() top level: num=0, op='+'
'2': num=2.  '*': push 2.  op='*'.  num=0
'(': num = evaluate()            <-- sub-expression "5+5*2"
      inside: '5': num=5.  '+': push 5.  op='+'.  num=0
              '5': num=5.  '*': push 5.  op='*'.  num=0
              '2': num=2.  ')': break.  flush '*': push 5*2=10.
              stack = [5,10].  return 15.
   num=15.  '/': stack.push(2 * 15) = 30.  op='/'.  num=0
'3': num=3.  '+': stack.push(30 / 3) = 10.  op='+'.  num=0
'(': evaluate()                  <-- sub-expression "6/2+8"
      '6': num=6.  '/': push 6.  op='/'.  num=0
      '2': num=2.  '+': push 6/2 = 3.  op='+'.  num=0
      '8': num=8.  end/')': flush '+': push 8.  stack=[3,8].  return 11.
   num=11.  end: flush '+': push 11.
   stack = [10, 11].  sum = 21 ✓
```

Each `(` and `)` pair defines a recursion boundary: the inner `evaluate` call returns an integer (`15`, `11`) that the outer frame processes identically to a digit-parsed operand. The shared `index` resumes the outer scan immediately after each `)`, yielding `2 * 15 / 3 + 11 = 10 + 11 = 21`.

## Complexity

**Time.** Each character is consumed exactly once across all recursive calls:

$$
T(n) = O(n)
$$

**Space.** The recursion call stack and operand stacks hold at most $O(n)$ entries combined:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Basic Calculator** ([8.11](basic-calculator.md)): omits `*` and `/`, reducing to the sign-stack special case.
- **Basic Calculator II** ([8.10](basic-calculator-ii.md)): omits parentheses, reducing to the pending-term special case.
- **Evaluate Reverse Polish Notation** ([8.6](evaluate-reverse-polish-notation.md)): the postfix evaluator consumed by `BasicCalculator.kt`'s infix-to-postfix pipeline.
- **Interview follow-up:** "Why is the shared `index` essential?" Each `evaluate()` call must resume the outer scan immediately after its closing `)`. A local index would fail to advance the caller's position, causing the outer frame to rescan the sub-expression. A single shared cursor across all recursion frames mirrors the deserialization pattern in [5.6](../ch05-trees/serialize-and-deserialize-binary-tree.md).
