# 12.3 Generate Parentheses

> **Source:** [`src/main/kotlin/string/backtracking/GenerateParantheses.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/backtracking/GenerateParantheses.kt)
> **Pattern:** balance-constrained · **Core page**

## The Problem

Given a positive integer `n`, generate and return all distinct strings of length `2n` composed of `n` opening parentheses `'('` and `n` closing parentheses `')'` that are well-formed. A string is well-formed if every opening `'('` is matched by a corresponding closing `')'` in valid nesting order, which holds if and only if no prefix contains more `')'` than `'('` and the total counts of `'('` and `')'` are both `n`. The result may be returned in any order.

- Constraints: $1 \le n \le 8$.

## Examples

```
Input:  n = 3
Output: ["((()))", "(()())", "(())()", "()(())", "()()()"]
Explanation: With 3 pairs (length 6), every valid string starts with '(' and maintains
             at least as many '(' as ')' in every prefix. Exactly C_3 = (1/4) * C(6, 3)
             = 5 strings satisfy this balance condition.
```

```
Input:  n = 1
Output: ["()"]
Explanation: With 1 pair (length 2), "()" is the only well-formed arrangement. The
             alternative ")(" is invalid because its prefix ")" has more closing than
             opening parentheses.
```

<figure>
<img src="../figures/ch12_generate_parentheses.svg" alt="Generate Parentheses diagram"/>
</figure>

## Intuition: Two Counters Encode the Balance Constraint

Trace `n = 2` starting with two `'('` and two `')'` left to place, written as the remaining budget `(open = 2, close = 2)`. At the empty string `""`, `close` equals `open`, so appending `')'` would create an unmatched closing bracket and is blocked immediately; the only legal move is `'('`, giving `"("` with state `(1, 2)`. From `"("`, both choices are legal: appending `'('` reaches `"(("` at `(0, 2)` (which can only finish as `"(())"`), while appending `')'` reaches `"()"` at `(1, 1)` (which must open next and finishes as `"()()"`). Invalid strings such as `")("` or `"))(("` are never started.

By contrast, for $n$ pairs of parentheses, generating all $2^{2n} = 4^n$ binary strings of `'('` and `')'` and validating each leaf afterward wastes nearly all of its work on unbalanced prefixes. At $n = 8$, the exhaustive baseline inspects $2^{16} = 65{,}536$ full strings even though only the $n$-th Catalan number $C_n = \frac{1}{n+1}\binom{2n}{n}$ (for $n = 8$, $C_8 = \frac{1}{9}\binom{16}{8} = 1{,}430$) are well-formed.

The mathematical invariant that prunes every invalid branch at its earliest violation is the **Dyck prefix-balance condition**: a string of $n$ `'('` and $n$ `')'` characters is well-formed if and only if every prefix contains at least as many `'('` as `')'`, and the final counts are equal. Tracking the remaining budgets `open` (unplaced `'('`) and `close` (unplaced `')'`) encodes this condition as:

$$
0 \le \text{open} \le \text{close} \le n
$$

In the algorithm, this invariant translates into two $O(1)$ branch guards:
- Appending `'('` is legal whenever `open > 0`, decrementing `open` by `1`.
- Appending `')'` is legal only when `close > open` (strictly more `')'` remain than `'('`, meaning strictly more `'('` have already been placed than `')'`), decrementing `close` by `1`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Enforcing `open > 0` and `close > open` before recursing guarantees that every reachable state `(open, close)` satisfies $0 \le \text{open} \le \text{close} \le n$. Every leaf reached at `(0, 0)` is well-formed by construction, and zero invalid strings are ever materialized.

</div>

<figure>
<img src="../figures/ch12_generate_parentheses_trace.svg" alt="Generate Parentheses Catalan Balance-Barrier Pruning Tree"/>
</figure>

For `n = 2`, the state progression table below tracks the remaining budgets and which transitions are admitted or pruned:

| State `(open, close)` | Buffer `current` | `'('` Branch (`open > 0`) | `')'` Branch (`close > open`) | Outcome |
|-----------------------|------------------|---------------------------|-------------------------------|---------|
| `(2, 2)` | `""` | Allowed -> `(1, 2)` | Pruned (`2 <= 2`) | Explore `"("` |
| `(1, 2)` | `"("` | Allowed -> `(0, 2)` | Allowed -> `(1, 1)` | Branch both ways |
| `(0, 2)` | `"(("` | Pruned (`0 == 0`) | Allowed -> `(0, 1)` | Forced `')'` |
| `(0, 1)` | `"(()"` | Pruned (`0 == 0`) | Allowed -> `(0, 0)` | Record `"(())"` |
| `(1, 1)` | `"()"` | Allowed -> `(0, 1)` | Pruned (`1 <= 1`) | Explore `"()("` |
| `(0, 1)` | `"()("` | Pruned (`0 == 0`) | Allowed -> `(0, 0)` | Record `"()()"` |

<div class="callout warn">
<span class="label">Convention trap</span>

The reference implementation counts *remaining* characters downward (`open - 1`, `close - 1`), so the closing guard is `close > open`. Under the alternative *placed-count* convention (`open + 1`, `close + 1`), the inequality reverses to `placedClose < placedOpen`. Mixing the two conventions causes either empty output or unbalanced strings.

</div>

**In-place buffer restoration:** Appending a character and removing the last character (`setLength(len - 1)` or `deleteCharAt`) maintains a single mutable `StringBuilder`, following the same undo contract used with mutable lists in [Subsets](subsets.md).

## Approach 1: Exhaustive Generation and Filtering

Generating all $2^{2n} = 4^n$ strings of length $2n$ and filtering for well-formed strings works for $n = 3$ but grows rapidly: at $n = 8$, it inspects $2^{16} = 65{,}536$ strings even though only $\frac{1}{9}\binom{16}{8} = 1{,}430$ are valid.

## Approach 2: Balance-Pruned Backtracking (Optimal)

```kotlin
class GenerateParantheses {
    /**
     * @param n number of parentheses pairs
     * @return  all well-formed strings of n pairs
     */
    fun generateParenthesis(n: Int): List<String> {
        val result = mutableListOf<String>()
        generate(n, n, StringBuilder(), result)
        return result
    }

    fun generate(open: Int, close: Int, current: StringBuilder, result: MutableList<String>) {
        if (open == 0 && close == 0) {                     // all placed: complete
            result.add(current.toString())
            return
        }

        if (open > 0) {                                    // a '(' is always legal
            current.append("(")
            generate(open - 1, close, current, result)
            current.setLength(current.length - 1)          // undo
        }

        if (close > open) {                                // ')' only while a '(' is open
            current.append(")")
            generate(open, close - 1, current, result)
            current.deleteCharAt(current.length - 1)       // undo
        }
    }
}
```

```java
import java.util.*;

public class GenerateParentheses {
    /**
     * @param n number of parentheses pairs
     * @return  all well-formed strings of n pairs
     */
    public List<String> generateParenthesis(int n) {
        List<String> result = new ArrayList<>();
        backtrack(n, n, new StringBuilder(), result);
        return result;
    }

    private void backtrack(int open, int close, StringBuilder sb, List<String> result) {
        if (open == 0 && close == 0) {                     // all placed: complete
            result.add(sb.toString());
            return;
        }

        if (open > 0) {                                    // a '(' is always legal
            sb.append('(');
            backtrack(open - 1, close, sb, result);
            sb.setLength(sb.length() - 1);                 // undo
        }

        if (close > open) {                                // ')' only while a '(' is open
            sb.append(')');
            backtrack(open, close - 1, sb, result);
            sb.setLength(sb.length() - 1);                 // undo
        }
    }
}
```

```cpp
#include <string>
#include <vector>

class GenerateParentheses {
    void backtrack(int open, int close, std::string& cur, std::vector<std::string>& result) {
        if (open == 0 && close == 0) {                     // all placed: complete
            result.push_back(cur);
            return;
        }

        if (open > 0) {                                    // a '(' is always legal
            cur.push_back('(');
            backtrack(open - 1, close, cur, result);
            cur.pop_back();                                // undo
        }

        if (close > open) {                                // ')' only while a '(' is open
            cur.push_back(')');
            backtrack(open, close - 1, cur, result);
            cur.pop_back();                                // undo
        }
    }

public:
    /**
     * @param n number of parentheses pairs
     * @return  all well-formed strings of n pairs
     */
    std::vector<std::string> generateParenthesis(int n) {
        std::vector<std::string> result;
        std::string cur;
        backtrack(n, n, cur, result);
        return result;
    }
};
```

```python
def generate_parenthesis(n: int) -> list[str]:
    """
    @param n: number of parentheses pairs
    @return:  all well-formed strings of n pairs
    """
    result = []
    current = []

    def backtrack(open: int, close: int) -> None:
        if open == 0 and close == 0:             # all placed: complete
            result.append("".join(current))
            return

        if open > 0:                             # a '(' is always legal
            current.append("(")
            backtrack(open - 1, close)
            current.pop()                        # undo

        if close > open:                         # ')' only while a '(' is open
            current.append(")")
            backtrack(open, close - 1)
            current.pop()                        # undo

    backtrack(n, n)
    return result
```

```rust
impl Solution {
    /// @param n number of parentheses pairs
    /// @return  all well-formed strings of n pairs
    pub fn generate_parenthesis(n: i32) -> Vec<String> {
        let mut result = Vec::new();
        let mut current = String::new();

        fn backtrack(open: i32, close: i32, current: &mut String, result: &mut Vec<String>) {
            if open == 0 && close == 0 {             // all placed: complete
                result.push(current.clone());
                return;
            }

            if open > 0 {                            // a '(' is always legal
                current.push('(');
                backtrack(open - 1, close, current, result);
                current.pop();                       // undo
            }

            if close > open {                        // ')' only while a '(' is open
                current.push(')');
                backtrack(open, close - 1, current, result);
                current.pop();                       // undo
            }
        }

        backtrack(n, n, &mut current, &mut result);
        result
    }
}
```

## Dry Run

**Input:** `n = 2`.

```
backtrack(open=2, close=2):
  '(' legal: append "(".  backtrack(1, 2):
    '(' legal: append -> "((".  backtrack(0, 2):
      '(' not legal (open=0).  ')' legal (2>0): append -> "(()".  backtrack(0, 1):
        '(' no.  ')' legal (1>0): append -> "(())".  backtrack(0,0): record "(())".
        undo -> "(()".
      undo -> "((".
    undo -> "(".
    ')' legal (2>1): append -> "()".  backtrack(1, 1):
      '(' legal: append -> "()(".  backtrack(0, 1):
        ')' legal: append -> "()()".  record.
      undo -> "()".
      ')' legal (1>1)? no.  return.
    undo -> "(".
  undo -> "".
  ')' legal (2>2)? no.  return.

result: ["(())", "()()"] ✓
```

The guard `close > open` maintains the prefix-balance invariant by construction at every step. Invalid strings such as `")("` are never started because the first character can only be `(`.

## Complexity

Let $n$ denote the number of parenthesis pairs.

**Time.** The number of outputs equals the $n$-th Catalan number $C_n = \frac{1}{n+1}\binom{2n}{n}$, with $O(n)$ string-copy work per leaf:

$$
T(n) = O\left(n \cdot \binom{2n}{n}\right)
$$

At each `(0, 0)` leaf, `current.toString()` copies $2n$ characters into `result`, and the total number of valid leaves is bounded by $\binom{2n}{n}$.

**Space.** Recursion stack depth ($O(n)$) plus output storage:

$$
S(n) = O\left(n \cdot \binom{2n}{n}\right)
$$

Excluding the returned output list, the shared `StringBuilder` and recursion stack use $O(n)$ auxiliary memory (depth $2n$).

## Variants and Follow-Ups

- **Valid Parentheses** ([8.1](../ch08-stacks/valid-parentheses.md)): Verifies whether a given string is balanced; this problem is the corresponding generation inverse.
- **Minimum Add To Make Parentheses Valid** ([`src/main/kotlin/stack/MinimumAddtoMakeParenthesesValid.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinimumAddtoMakeParenthesesValid.kt)): Counts unmatched closing and opening parentheses greedily in a single pass without recursion.
- **Unique Binary Search Trees II / Catalan Family**: Shares the same Catalan-number recurrence and recursive structure.
- **Follow-up question:** Why is `close > open` (remaining) equivalent to `close < open` (placed)? Under the count-down convention, `close > open` indicates that more `)` remain unplaced than `(`, which means fewer `)` have been placed than `(`. Reversing the counting direction flips the inequality sign.
