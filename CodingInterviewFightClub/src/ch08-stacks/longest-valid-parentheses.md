# 8.9 Longest Valid Parentheses

> **Source:** [`src/main/kotlin/stack/LongestValidParanthesis.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/LongestValidParanthesis.kt)
> **Pattern:** Index stack with a base sentinel · **Core page**

## The Problem

Given a string containing the characters `'('` and `')'`, return the length of the **longest valid (well-formed) parentheses substring**.

- Constraints: $0 \le n \le 3 \times 10^4$; the string consists exclusively of `'('` and `')'`.

## Examples

```
Input:  s = "(()"
Output: 2
Explanation: The longest valid contiguous substring is "()" at indices 1..2,
  which has length 2. The leading '(' at index 0 is unmatched.

Input:  s = ")()())"
Output: 4
Explanation: The longest valid contiguous substring is "()()" at indices 1..4,
  which has length 4. Both the leading ')' and trailing ')' are unmatched.

Input:  s = ""
Output: 0
Explanation: An empty string contains no valid parentheses substring, so the
  maximum length is 0.
```

<figure>
<img src="../figures/ch08_longest_valid_parentheses.svg" alt="Longest Valid Parentheses diagram"/>
</figure>

## Intuition: Store Indices on the Stack and Maintain a Base Index for Broken Chains

Consider `s = ")()())"`. The leading `')'` at index `0` has no preceding `'('`, so it acts as a permanent wall at index `0` that no valid substring can cross. Next, `'('` at index `1` matches `')'` at index `2`, yielding a valid span that reaches back to the wall (`2 - 0 = 2`, `"()"`). Then `'('` at index `3` matches `')'` at index `4`; because index `1` was already popped, the wall at `0` is still exposed on the stack, so the span automatically merges both adjacent pairs into `4 - 0 = 4` (`"()()"`). Finally, `')'` at index `5` pops the old wall and becomes the new wall at `5`. By contrast, testing every substring `s[l..r]` of an $n$-character string requires $O(n^3)$ time by brute force or $O(n^2)$ time with incremental balance counters, both of which exceed limits at $n = 3 \times 10^4$, while a single running balance counter fails on unclosed prefixes such as `"(()"` that never return to zero.

Whereas [8.1](valid-parentheses.md) validates whether an entire string is balanced, this problem requires measuring the longest valid contiguous substring within an arbitrarily unbalanced string. The stack therefore stores **indices** rather than characters, and initializes with a sentinel `-1` representing the wall immediately preceding index `0`:

```
stack = [-1]                 # base: the position before the current chain
for i in s.indices:
    if s[i] == '(': stack.push(i)
    else:
        stack.pop()          # match the last '(' (or remove the base)
        if stack.empty(): stack.push(i)      # unmatched ')': new base at i
        else: maxLen = max(maxLen, i - stack.last())
```

<div class="callout keyidea">
<span class="label">Key idea</span>

The bottom element of the stack always holds the index of the most recent unmatched `')'` (or `-1` initially), while elements above it hold unmatched `'('` indices. After popping a matched `'('` at index `i`, the newly exposed `stack.top` is the exact boundary immediately preceding the maximal valid substring ending at `i`, giving length `i - stack.top`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

When an unmatched `')'` pops the sentinel base and leaves the stack empty, index `i` must be pushed immediately as the new base. Failing to push `i` would cause the next `')'` to pop from an empty stack or merge disconnected valid chains across an invalid `')'` barrier.

</div>

Tracing `s = ")()())"` demonstrates how the base resets at index `0` and index `5`:

| Index `i` | `s[i]` | Action | Stack After Step | Valid Length | `maxLen` |
|---|---|---|---|---|---|
| Init | `-` | Push sentinel `-1` | `[-1]` | `0` | `0` |
| 0 | `')'` | Pop `-1` (empty); push new base `0` | `[0]` | `0` | `0` |
| 1 | `'('` | Push `1` | `[0, 1]` | `0` | `0` |
| 2 | `')'` | Pop `1`; span `2 - 0 = 2` | `[0]` | `2` | `2` |
| 3 | `'('` | Push `3` | `[0, 3]` | `0` | `2` |
| 4 | `')'` | Pop `3`; span `4 - 0 = 4` | `[0]` | `4` | `4` |
| 5 | `')'` | Pop `0` (empty); push new base `5` | `[5]` | `0` | `4` |

Initializing the stack with `-1` allows a valid substring starting at index `0` to measure its length uniformly via `i - (-1)`, following the index-span technique used in [8.3](daily-temperatures.md) and [8.5](largest-rectangle-in-histogram.md).

## Approach 1: Dynamic Programming ($O(n)$)

Let `dp[i]` denote the length of the longest valid substring ending at index `i`. Whenever `s[i] == ')'` and the character immediately before the valid block ending at `i - 1` (at index `p = i - dp[i - 1] - 1`) is a matching `'('`, the recurrence extends the enclosed block by `2` and prepends any immediately preceding valid block ending at `p - 1`:

$$
dp[i] = 2 + dp[i - 1] + dp[i - dp[i - 1] - 2]
$$

In the DP pass, this equation reuses the inner valid length `dp[i - 1]` and chains any adjacent valid prefix ending at `i - dp[i - 1] - 2`, achieving $O(n)$ time and space at the cost of explicit index-bound checks.

## Approach 2: Stack of Indices with a Base Sentinel (Optimal)

```kotlin
class LongestValidParanthesis {
    /**
     * @param s parentheses string
     * @return  length of the longest valid substring
     */
    fun longestValidParentheses(s: String): Int {
        val stack = ArrayDeque<Int>()
        stack.addLast(-1)                 // base before the first chain
        var maxLen = 0

        for (i in s.indices) {
            if (s[i] == '(') {
                stack.addLast(i)          // push the index of '('
            } else {
                stack.removeLast()        // match the last '(' (or drop the base)

                if (stack.isEmpty()) {
                    stack.addLast(i)      // unmatched ')': new base, chain broken
                } else {
                    maxLen = maxOf(maxLen, i - stack.last())
                }
            }
        }
        return maxLen
    }
}
```

```java
import java.util.*;

public class LongestValidParentheses {
    /**
     * @param s parentheses string
     * @return  length of the longest valid substring
     */
    public int longestValidParentheses(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        stack.push(-1);                            // base before the first chain
        int max = 0;

        for (int i = 0; i < s.length(); i++) {
            if (s.charAt(i) == '(') {
                stack.push(i);                     // push the index of '('
            } else {
                stack.pop();                       // match the last '(' (or drop the base)

                if (stack.isEmpty()) {
                    stack.push(i);                 // unmatched ')': new base
                } else {
                    max = Math.max(max, i - stack.peek());
                }
            }
        }

        return max;
    }
}
```

```cpp
#include <stack>
#include <string>

class LongestValidParentheses {
public:
    /**
     * @param s parentheses string
     * @return  length of the longest valid substring
     */
    int longestValidParentheses(std::string s) {
        std::stack<int> st;
        st.push(-1);                               // base before the first chain
        int max = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(') {
                st.push(i);                        // push the index of '('
            } else {
                st.pop();                          // match the last '(' (or drop the base)

                if (st.empty()) {
                    st.push(i);                    // unmatched ')': new base
                } else {
                    max = std::max(max, i - st.top());
                }
            }
        }

        return max;
    }
};
```

```python
def longest_valid_parentheses(s: str) -> int:
    """
    @param s: parentheses string
    @return:  length of the longest valid substring
    """
    stack = [-1]                     # base before the first chain
    max_len = 0

    for i, c in enumerate(s):
        if c == "(":
            stack.append(i)          # push the index of '('
        else:
            stack.pop()              # match the last '(' (or drop the base)

            if not stack:
                stack.append(i)      # unmatched ')': new base, chain broken
            else:
                max_len = max(max_len, i - stack[-1])

    return max_len
```

```rust
impl Solution {
    /// @param s parentheses string
    /// @return  length of the longest valid substring
    pub fn longest_valid_parentheses(s: String) -> i32 {
        let mut stack: Vec<i32> = vec![-1]; // base index before the first valid chain
        let mut max_len = 0;

        for (i, byte) in s.bytes().enumerate() {
            let idx = i as i32;
            if byte == b'(' {
                stack.push(idx);
                continue;
            }
            stack.pop();
            match stack.last() {
                Some(&base) => max_len = max_len.max(idx - base),
                None => stack.push(idx),
            }
        }

        max_len
    }
}
```

## Dry Run

**Input:** `s = ")()())"`.

```
stack = [-1], maxLen = 0
i=0 ')': pop -> empty.  push 0.  stack=[0].           (base reset: chain broken before index 0)
i=1 '(': push 1.  stack=[0,1]
i=2 ')': pop 1.  top=0 -> maxLen = max(0, 2-0) = 2.   ("()" at 1..2)
i=3 '(': push 3.  stack=[0,3]
i=4 ')': pop 3.  top=0 -> maxLen = max(2, 4-0) = 4.   ("()()" at 1..4)
i=5 ')': pop 0 -> empty.  push 5.  stack=[5].         (final ')' breaks the chain)

Output: 4 ✓
```

The unmatched `')'` at `i = 0` replaces `-1` with `0` as the base index, so the valid chain beginning at index `1` measures `2 - 0 = 2` and `4 - 0 = 4`. The trailing `')'` at `i = 5` pops the base and resets it to `5`. Similarly, `"(()"` pushes `0`, pushes `1`, and pops `1` on `')'` to yield `2 - 0 = 2`.

## Complexity

**Time.** The algorithm performs one linear pass over the string, pushing and popping each index at most once:

$$
T(n) = O(n)
$$

**Space.** The stack stores at most $n + 1$ indices:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Valid Parentheses** ([8.1](valid-parentheses.md)): validates an entire string using a character stack; this problem extends the stack to store indices and a base sentinel for substring length measurement.
- **Minimum Add To Make Parentheses Valid** (`stack/MinimumAddtoMakeParenthesesValid.kt`): counts unmatched parentheses using scalar balance counters.
- **Longest Valid Parentheses (DP):** computes `dp[i] = 2 + dp[i - 1] + dp[i - dp[i - 1] - 2]` when `s[i] == ')'` has a valid match; a two-pass constant-space counter scan (left-to-right then right-to-left) also achieves $O(n)$ time and $O(1)$ space.
- **Interview follow-up:** *Why must the stack store indices instead of characters?* A character stack verifies local matching but cannot compute the span of a contiguous valid substring. Measuring `i - stack.top()` requires both the current index and the index of the last unmatched boundary, which the `-1` sentinel and base resets maintain across broken chains.
