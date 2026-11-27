# 8.6 Evaluate Reverse Polish Notation

> **Source:** [`src/main/kotlin/stack/EvaluateReversePolishNotation.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/EvaluateReversePolishNotation.kt)
> **Pattern:** Stack-based postfix arithmetic · **Core page**

## The Problem

Given an array of tokens representing an arithmetic expression in **Reverse Polish Notation** (postfix notation, where each operator follows its two operands, as in `"3 4 +"` for `3 + 4`), return its integer value. The valid operators are `+`, `-`, `*`, and `/`. Integer division truncates **toward zero**, and the input expression is guaranteed to be valid.

- Constraints: $1 \le n \le 10^4$; each token is either a valid integer or one of the four operators; all intermediate and final values fit in a 32-bit signed integer.

## Examples

```
Input:  tokens = ["2", "1", "+", "3", "*"]
Output: 9
Explanation: Push 2 and 1; '+' pops both and pushes 2 + 1 = 3; push 3; '*' pops
  both and pushes 3 * 3 = 9.

Input:  tokens = ["4", "13", "5", "/", "+"]
Output: 6
Explanation: '/' applies to 13 and 5 giving 13 / 5 = 2 (truncated toward zero);
  then '+' evaluates 4 + 2 = 6.

Input:  tokens = ["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"]
Output: 22
Explanation: Step-by-step evaluation:
  9 + 3 = 12 -> 12 * (-11) = -132 -> 6 / (-132) = 0 (truncated toward zero)
  -> 10 * 0 = 0 -> 0 + 17 = 17 -> 17 + 5 = 22.
```

<figure>
<img src="../figures/ch08_evaluate_reverse_polish_notation.svg" alt="Evaluate Reverse Polish Notation diagram"/>
</figure>

## Intuition: Postfix Grammar Eliminates Parentheses and Precedence

Consider `tokens = ["4", "13", "5", "/", "+"]`. Reading left to right, pushing `4`, `13`, and `5` onto a stack leaves `[4, 13, 5]`; when `"/"` arrives, its two operands sit right on top (`5` as the divisor, `13` as the dividend), reducing the stack to `[4, 2]`; when `"+"` arrives, it consumes `2` and `4` to leave `[6]`. By contrast, repeatedly scanning a postfix array to locate the first operator and shifting the remaining tokens left after each reduction costs $O(n)$ per operator (where $n$ is the token count) and degrades to $O(n^2)$ time overall, while infix evaluation requires precedence tables or parentheses.

In Reverse Polish Notation (RPN), every binary operator immediately follows its two operands, corresponding directly to a post-order traversal of an expression tree (see [pattern-primer.md](pattern-primer.md)). Evaluation proceeds in a single left-to-right pass over a value stack: integer tokens are pushed onto the stack, and each operator pops the two most recent values, computes the binary operation, and pushes the result back onto the stack. By the structural invariant of postfix grammar, those two top values are always the operator's exact evaluated subtrees.

<div class="callout keyidea">
<span class="label">Key idea</span>

An RPN token stream is a linearized post-order traversal of an expression tree. A single value stack collapses each subtree to a scalar in $O(1)$ time as its root operator arrives, evaluating the entire expression in $O(n)$ time with zero tree-node allocations.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Two subtle traps cause incorrect results: first, LIFO popping yields the right-hand operand (`op2`) *before* the left-hand operand (`op1`), so non-commutative operators must compute `op1 - op2` and `op1 / op2`; second, integer division must truncate toward zero (`-13 / 5 = -2`), which Kotlin, Java, C++, and Rust perform natively, whereas Python requires `int(op1 / op2)` rather than floor division `//`.

</div>

Tracing `tokens = ["4", "13", "5", "/", "+"]` shows each operand push and subtree reduction:

| Step | Token | Action | Stack After Step |
|---|---|---|---|
| 1 | `"4"` | Push operand `4` | `[4]` |
| 2 | `"13"` | Push operand `13` | `[4, 13]` |
| 3 | `"5"` | Push operand `5` | `[4, 13, 5]` |
| 4 | `"/"` | Pop `op2 = 5`, `op1 = 13`; push `13 / 5 = 2` | `[4, 2]` |
| 5 | `"+"` | Pop `op2 = 2`, `op1 = 4`; push `4 + 2 = 6` | `[6]` (final answer) |

When the token stream ends, the single value remaining on the stack is the value of the entire expression.

## Approach 1: Construct an Expression Tree and Evaluate Recursively

Parsing the token stream into an abstract syntax tree (AST) and performing a recursive post-order traversal yields the correct result, but introduces unnecessary tree-node allocation. RPN is designed for direct stack evaluation, where the stack implicitly represents the active subtrees.

## Approach 2: Single-Pass Stack Evaluation (Optimal)

```kotlin
class EvaluateReversePolishNotation {
    private val SYMBOLS = setOf("+", "-", "*", "/")

    /**
     * @param tokens RPN tokens (integers and operators)
     * @return       the evaluated result
     */
    fun evalRPN(tokens: Array<String>): Int {
        val stack = mutableListOf<Int>()
        for (token in tokens) {
            if (token in SYMBOLS) {
                val op2 = stack.removeLast()          // second operand was pushed later
                val op1 = stack.removeLast()
                stack.add(operate(token[0], op1, op2))
            } else {
                stack.add(token.toInt())
            }
        }
        return stack.removeLast()
    }

    fun operate(symbol: Char, a: Int, b: Int): Int {
        return when (symbol) {
            '+' -> a + b
            '-' -> a - b
            '*' -> a * b
            '/' -> a / b                              // Kotlin: truncates toward zero
            else -> 0
        }
    }
}
```

```java
import java.util.*;

public class EvaluateReversePolishNotation {
    private static final Set<String> SYMBOLS = Set.of("+", "-", "*", "/");

    /**
     * @param tokens RPN tokens (integers and operators)
     * @return       the evaluated result
     */
    public int evalRPN(String[] tokens) {
        Deque<Integer> stack = new ArrayDeque<>();

        for (String t : tokens) {
            if (SYMBOLS.contains(t)) {
                int op2 = stack.pop();                 // second operand was pushed later
                int op1 = stack.pop();
                stack.push(switch (t) {
                    case "+" -> op1 + op2;
                    case "-" -> op1 - op2;
                    case "*" -> op1 * op2;
                    default -> op1 / op2;              // Java: truncates toward zero
                });
            } else {
                stack.push(Integer.parseInt(t));
            }
        }

        return stack.pop();
    }
}
```

```cpp
#include <cctype>
#include <stack>
#include <string>
#include <vector>

class EvaluateReversePolishNotation {
public:
    /**
     * @param tokens RPN tokens (integers and operators)
     * @return       the evaluated result
     */
    int evalRPN(std::vector<std::string>& tokens) {
        std::stack<int> st;

        for (auto& t : tokens) {
            if (t.size() == 1 && !std::isdigit(t[0])) {     // an operator
                int op2 = st.top(); st.pop();               // second operand pushed later
                int op1 = st.top(); st.pop();
                if (t == "+") st.push(op1 + op2);
                else if (t == "-") st.push(op1 - op2);
                else if (t == "*") st.push(op1 * op2);
                else st.push(op1 / op2);                    // C++: truncates toward zero
            } else {
                st.push(std::stoi(t));
            }
        }

        return st.top();
    }
};
```

```python
def eval_rpn(tokens: list[str]) -> int:
    """
    @param tokens: RPN tokens (integers and operators)
    @return:       the evaluated result
    """
    stack = []

    for t in tokens:
        if t in "+-*/":
            op2 = stack.pop()                # second operand was pushed later
            op1 = stack.pop()
            if t == "+":
                stack.append(op1 + op2)
            elif t == "-":
                stack.append(op1 - op2)
            elif t == "*":
                stack.append(op1 * op2)
            else:
                stack.append(int(op1 / op2)) # int() truncates toward zero (// would floor)
        else:
            stack.append(int(t))

    return stack[0]
```

```rust
impl Solution {
    /// @param tokens RPN tokens (integers and operators)
    /// @return       the evaluated result
    pub fn eval_rpn(tokens: Vec<String>) -> i32 {
        let mut stack: Vec<i32> = Vec::new();

        for token in &tokens {
            if let Ok(num) = token.parse::<i32>() {
                stack.push(num);
                continue;
            }
            let (Some(b), Some(a)) = (stack.pop(), stack.pop()) else {
                continue;
            };
            let result = match token.as_str() {
                "+" => a + b,
                "-" => a - b,
                "*" => a * b,
                _ => a / b, // Rust integer division truncates toward zero
            };
            stack.push(result);
        }

        stack.pop().unwrap_or(0)
    }
}
```

## Dry Run

**Input:** `tokens = ["4","13","5","/","+"]`.

```
stack = []
"4"  -> push 4.                   stack=[4]
"13" -> push 13.                  stack=[4,13]
"5"  -> push 5.                   stack=[4,13,5]
"/"  -> op2=5, op1=13 -> 13/5 = 2 (toward zero, not 2.6). push 2.   stack=[4,2]
"+"  -> op2=2, op1=4 -> 4+2 = 6.  push 6.                           stack=[6]
Result: 6 ✓
```

Negative-truncation case: `tokens = ["-13","5","/"]`:

```
"-13" -> push -13.   stack=[-13]
"5"   -> push 5.     stack=[-13,5]
"/"   -> op2=5, op1=-13 -> -13/5 = -2  (toward zero; Python's // would give -3)
Result: -2
```

In the first trace, `13 / 5` requires `op1 = 13` and `op2 = 5`, even though `5` is popped first. Reversing the pop order would evaluate `5 / 13 = 0`. Every subtraction and division operation depends on preserving this pop order.

## Complexity

**Time.** Each token is pushed and popped at most once, with $O(1)$ arithmetic per operator:

$$
T(n) = O(n)
$$

**Space.** In the worst case, the stack stores all pending operands:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Basic Calculator (infix with parentheses):** extends arithmetic evaluation to infix notation with precedence, requiring the shunting-yard algorithm (or operator/operand stacks) to convert infix to postfix before evaluation.
- **Design A Stack With Increment Operations** ([`src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/DesignAStackWithIncrementOperations.kt)): augments a LIFO structure with lazy range updates.
- **Exclusive Time Of Functions** ([`src/main/kotlin/stack/ExclusiveTimeOfFunctions.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/ExclusiveTimeOfFunctions.kt)): uses a stack of active function identifiers to account for nested execution intervals.
- **Interview follow-up:** *Why does RPN require no parentheses?* Each operator's position uniquely determines its operands as the two most recently pushed values on the stack. Stack-based virtual machines (such as the JVM and PostScript) use postfix bytecode for this reason.
