# 8.1 Valid Parentheses

> **Source:** [`src/main/kotlin/stack/ValidParentheses.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/ValidParentheses.kt)
> **Pattern:** Stack matching · **Core page**

## The Problem

Given a string `s` containing only the characters `'('`, `')'`, `'['`, `']'`, `'{'`, and `'}'`, return `true` if `s` is **valid**: every opening bracket is closed by a bracket of the same type in proper nesting order.

- Constraints: $1 \le n \le 10^4$.

## Examples

```
Input:  s = "()[]{}"
Output: true
Explanation: Each opening bracket '(', '[', and '{' is immediately closed by its
  matching closing bracket in valid order.

Input:  s = "(]"
Output: false
Explanation: The opening '(' is closed by ']', which is a different bracket type.

Input:  s = "([)]"
Output: false
Explanation: '[' opens inside '(', so ']' must close before ')'. Encountering ')'
  while '[' is still open violates proper nesting order.

Input:  s = "([])"
Output: true
Explanation: The inner '[' closes with ']' before the outer '(' closes with ')'.
```

<figure>
<img src="../figures/ch08_valid_parentheses.svg" alt="Valid Parentheses diagram"/>
</figure>

## Intuition: The Most Recent Opener Must Close First

A scalar counter per delimiter type fails because counts track balance without preserving nesting order: the string `"([)]"` has equal counts of every opener and closer yet violates proper nesting because `')'` attempts to close `'('` while `'['` remains open. Similarly, repeatedly scanning and erasing adjacent pairs `"()"`, `"[]"`, and `"{}"` requires up to $n/2$ passes, degrading to $O(n^2)$ time on nested inputs such as `"((((...))))"`.

Scanning left to right, an opening bracket cannot be validated immediately because its matching closer may appear arbitrarily far ahead. When a closing bracket is encountered, the only opening bracket it may legally match is the **most recent unclosed opener**: proper nesting in `([...])` requires closing `)` before `]`, so each closer matches the element pushed *last*. This last-in, first-out (LIFO) discipline defines a stack and collapses validation into a single $O(n)$ pass.

<div class="callout keyidea">
<span class="label">Key idea</span>

Maintaining a stack of unclosed opening brackets enforces the Dyck-language nesting invariant: at every index, the top of the stack holds the unique opening delimiter eligible to be closed next.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Three distinct failure conditions must be checked explicitly: encountering a closing bracket when the stack is empty (such as `")"`), encountering a closing bracket whose type mismatches the stack top (such as `"(]"`), and finishing the scan with unclosed openers remaining on the stack (such as `"(()"`). Omitting the final `stack.isEmpty()` check erroneously accepts prefixes of valid strings.

</div>

Tracing `s = "([{}])"` illustrates the push-and-match progression before the stack returns to empty:

| Index | Character | Action | Stack After Step (bottom to top) |
|---|---|---|---|
| 0 | `'('` | Push opener | `['(']` |
| 1 | `'['` | Push opener | `['(', '[']` |
| 2 | `'{'` | Push opener | `['(', '[', '{']` |
| 3 | `'}'` | Top is `'{'`: match and pop | `['(', '[']` |
| 4 | `']'` | Top is `'['`: match and pop | `['(']` |
| 5 | `')'` | Top is `'('`: match and pop | `[]` (valid) |

The algorithm pushes every opener, pops and verifies on every closer, and returns `stack.isEmpty()` after the scan completes.

## Approach 1: Stack Matching (Optimal)

Maintain a stack of unclosed opening brackets and validate every closing bracket against the current top.

```kotlin
class ValidParentheses {
    /**
     * @param s input string of bracket characters
     * @return  true iff every opener is matched in correct nesting order
     */
    fun isValid(s: String): Boolean {
        val stack = mutableListOf<Char>()
        val openingBraces = listOf('(', '[', '{')

        for (ch in s) {
            if (ch in openingBraces) {
                stack.add(ch)                    // opener: remember it, decide later
                continue
            }

            when {
                stack.isEmpty() -> return false                       // closer with no opener
                ch == ')' -> if (stack.last() == '(') stack.removeLast() else return false
                ch == '}' -> if (stack.last() == '{') stack.removeLast() else return false
                ch == ']' -> if (stack.last() == '[') stack.removeLast() else return false
            }
        }

        return stack.isEmpty()                   // any leftover opener is unmatched
    }
}
```

```java
import java.util.*;

public class ValidParentheses {
    /**
     * @param s input string of bracket characters
     * @return  true iff every opener is matched in correct nesting order
     */
    public boolean isValid(String s) {
        Deque<Character> stack = new ArrayDeque<>();

        for (char c : s.toCharArray()) {
            if (c == '(' || c == '[' || c == '{') {
                stack.push(c);                                       // opener: remember it
            } else {
                if (stack.isEmpty()) return false;                   // closer with no opener
                char top = stack.pop();
                if ((c == ')' && top != '(') ||
                    (c == ']' && top != '[') ||
                    (c == '}' && top != '{')) return false;          // mismatch
            }
        }

        return stack.isEmpty();                                      // any leftover opener?
    }
}
```

```cpp
#include <stack>
#include <string>

class ValidParentheses {
public:
    /**
     * @param s input string of bracket characters
     * @return  true iff every opener is matched in correct nesting order
     */
    bool isValid(std::string s) {
        std::stack<char> st;

        for (char c : s) {
            if (c == '(' || c == '[' || c == '{') {
                st.push(c);                                          // opener: remember it
            } else {
                if (st.empty()) return false;                        // closer with no opener
                char top = st.top(); st.pop();
                if ((c == ')' && top != '(') ||
                    (c == ']' && top != '[') ||
                    (c == '}' && top != '{')) return false;          // mismatch
            }
        }

        return st.empty();                                           // any leftover opener?
    }
};
```

```python
def is_valid(s: str) -> bool:
    """
    @param s: input string of bracket characters
    @return:  true iff every opener is matched in correct nesting order
    """
    stack = []
    pairs = {")": "(", "]": "[", "}": "{"}

    for ch in s:
        if ch in pairs:                      # closer
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)                 # opener: remember it

    return not stack
```

```rust
impl Solution {
    /// @param s input string of bracket characters
    /// @return  true iff every opener is matched in correct nesting order
    pub fn is_valid(s: String) -> bool {
        let mut stack = Vec::with_capacity(s.len());

        for c in s.chars() {
            match c {
                '(' | '[' | '{' => stack.push(c),
                ')' if stack.pop() == Some('(') => {}
                ']' if stack.pop() == Some('[') => {}
                '}' if stack.pop() == Some('{') => {}
                _ => return false,
            }
        }

        stack.is_empty()
    }
}
```

## Dry Run

**Input:** `s = "([)]"` (invalid nesting).

```
stack = []
'(' opener -> push.   stack = ['(']
'[' opener -> push.   stack = ['(', '[']
')' closer -> top '[' != '(' -> return false
```

**Input:** `s = "([])"` (valid nesting).

```
stack = []
'(' -> push.    stack = ['(']
'[' -> push.    stack = ['(', '[']
']' -> top '[' matches -> pop.   stack = ['(']
')' -> top '(' matches -> pop.   stack = []
end -> stack.isEmpty() -> true
```

In `"([)]"`, the closing `')'` must match the most recent opener `'['` and fails immediately. The LIFO ordering of the stack captures the exact nesting hierarchy.

## Complexity

**Time.** Single pass in which each character is pushed and popped at most once:

$$
T(n) = O(n)
$$

**Space.** At most $n$ unclosed openers on the stack:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Minimum Remove to Make Valid Parentheses** ([`src/main/kotlin/stack/MinimumRemoveToMakeValidParentheses.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinimumRemoveToMakeValidParentheses.kt)): Uses the same stack matcher, recording unmatched closers and leftover openers for removal rather than returning `false`.
- **Longest Valid Parentheses** ([`src/main/kotlin/stack/LongestValidParanthesis.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/LongestValidParanthesis.kt)): Stores indices with a sentinel base on the stack to compute the maximum span between unmatched positions.
- **Generate Parentheses:** Inverts the validator into a recursive generator by maintaining opener and closer counts such that `)` never exceeds `(`.
- **Interview follow-up:** *Why are separate counters for each bracket type insufficient?* Counters verify total balance but discard relative ordering: `"([)]"` has balanced counts for every bracket type yet violates nesting order. A single counter suffices only when the alphabet contains one bracket pair such as `()`.
