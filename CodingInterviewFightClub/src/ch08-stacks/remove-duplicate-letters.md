# 8.19 Remove Duplicate Letters

> **Source:** [`src/main/kotlin/stack/RemoveDuplicateLetters.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/RemoveDuplicateLetters.kt)
> **Pattern:** Monotonic stack with last-occurrence guards · **Core page**

## The Problem

Given a lowercase ASCII string `s`, return the **lexicographically smallest** subsequence that contains every distinct character of `s` exactly once, preserving relative order.

- Constraints: $1 \le n \le 10^4$; `s` consists of lowercase English letters.

## Examples

```
Input:  s = "bcabc"
Output: "abc"
Explanation: The distinct characters are {a, b, c}. Valid subsequences containing
  each once include "bca", "bac", "cab", and "abc"; the lexicographically smallest
  is "abc" (indices 2, 3, 4).

Input:  s = "cbacdcbc"
Output: "acdb"
Explanation: The distinct characters are {a, b, c, d}. Selecting indices (2, 3, 4, 6)
  forms "acdb", which is lexicographically smaller than any other valid subsequence
  such as "adbc" or "bacd".
```

<figure>
<img src="../figures/ch08_remove_duplicate_letters.svg" alt="Remove Duplicate Letters diagram"/>
</figure>

## Intuition: A Monotonic Stack Guarded by Last Occurrence

Sorting the distinct characters alphabetically fails because relative order in `s` must be preserved (for `s = "cbacdcbc"`, `'a'` appears before `'c'` and `'d'` before `'b'`, yielding `"acdb"` rather than `"abcd"`). Repeatedly scanning the remaining suffix for the smallest character that still allows all remaining letters to appear after it is correct, yet rescans up to $26n$ positions.

To construct the lexicographically smallest subsequence in a single pass, maintain a stack of chosen characters in monotonically increasing order, augmented with two $O(1)$ lookup tables: `lastIndex[ch]` (the final position of `ch` in `s`) and `inStack[ch]` (whether `ch` is already placed on the stack). For each character `c` at index `i`, if `inStack[c]` is true, skip `c`. Otherwise, repeatedly pop any lexicographically larger character at the top of the stack provided that character appears again later in the string (`lastIndex[top] > i`):

```kotlin
val lastIndex = IntArray(26) { -1 }
val inStack = BooleanArray(26)
val stack = ArrayDeque<Char>()

for (i in s.indices) lastIndex[s[i] - 'a'] = i

for (i in s.indices) {
    val c = s[i]
    if (inStack[c - 'a']) continue                  // already placed: skip

    while (stack.isNotEmpty() && stack.last() > c && lastIndex[stack.last() - 'a'] > i) {
        inStack[stack.removeLast() - 'a'] = false   // pop: it appears again later
    }

    stack.add(c)
    inStack[c - 'a'] = true
}
return stack.joinToString("")
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Popping `top > c` improves the lexicographical prefix whenever `lastIndex[top] > i` guarantees that `top` can still be re-inserted later. Combining a monotonic increasing stack with `lastIndex` and `inStack` guards achieves $O(n)$ time and $O(1)$ auxiliary space over the 26-letter alphabet.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Skipping `c` when `inStack[c]` is already `true` must happen *before* the `while` loop. If a duplicate `c` already on the stack were allowed to enter the pop loop, it could pop smaller-or-larger intervening characters that were already anchored in optimal order relative to the earlier placement of `c`.

</div>

Tracing `s = "bcabc"` (`lastIndex`: `'a' -> 2`, `'b' -> 3`, `'c' -> 4`) demonstrates the guarded pops:

| Index `i` | `c` | `inStack[c]` | Popped Characters (`top > c` & `last > i`) | Stack After Step |
|---|---|---|---|---|
| 0 | `'b'` | `false` | None | `['b']` |
| 1 | `'c'` | `false` | None (`'b' < 'c'`) | `['b', 'c']` |
| 2 | `'a'` | `false` | Pop `'c'` (`4 > 2`), Pop `'b'` (`3 > 2`) | `['a']` |
| 3 | `'b'` | `false` | None (`'a' < 'b'`) | `['a', 'b']` |
| 4 | `'c'` | `false` | None (`'b' < 'c'`) | `['a', 'b', 'c']` (`"abc"`) |

Because each character is pushed and popped at most once per occurrence, the total work is linear in $n$.

## Approach 1: Iterative Greedy Minimum Selection ($O(26n)$)

In each round, identify the smallest available character whose suffix still contains all remaining distinct characters, append it to the result, and discard all occurrences of that character from the remaining suffix. This strategy is correct, but rescanning the string up to 26 times incurs $O(26n)$ work.

## Approach 2: Monotonic Stack with Last-Occurrence Table (Optimal)

Precompute the final index of each character in one linear pass, then perform a single monotonic-stack pass over `s`.

```kotlin
class RemoveDuplicateLetters {
    /**
     * @param s input string
     * @return  smallest lexicographic result with each letter once
     */
    fun removeDuplicateLetters(s: String): String {
        val lastIndex = IntArray(26) { -1 }
        val inStack = BooleanArray(26)
        val stack = ArrayDeque<Char>()

        for (i in s.indices) lastIndex[s[i] - 'a'] = i

        for (i in s.indices) {
            val c = s[i]

            if (inStack[c - 'a']) continue

            while (stack.isNotEmpty() && stack.last() > c && lastIndex[stack.last() - 'a'] > i) {
                inStack[stack.removeLast() - 'a'] = false
            }

            stack.add(c)
            inStack[c - 'a'] = true
        }
        return stack.joinToString("")
    }
}
```

```java
import java.util.*;

public class RemoveDuplicateLetters {
    /**
     * @param s input string
     * @return  smallest lexicographic result with each letter once
     */
    public String removeDuplicateLetters(String s) {
        int[] last = new int[26];
        boolean[] placed = new boolean[26];
        Deque<Character> stack = new ArrayDeque<>();

        for (int i = 0; i < s.length(); i++) last[s.charAt(i) - 'a'] = i;

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (placed[c - 'a']) continue;

            while (!stack.isEmpty() && stack.peek() > c && last[stack.peek() - 'a'] > i) {
                placed[stack.pop() - 'a'] = false;
            }

            stack.push(c);
            placed[c - 'a'] = true;
        }

        StringBuilder sb = new StringBuilder();

        for (char c : stack) sb.append(c);
        return sb.reverse().toString();
    }
}
```

```cpp
#include <string>
#include <vector>

class RemoveDuplicateLetters {
public:
    /**
     * @param s input string
     * @return  smallest lexicographic result with each letter once
     */
    std::string removeDuplicateLetters(std::string s) {
        std::vector<int> last(26, -1);
        std::vector<bool> placed(26, false);
        std::string stack;

        for (int i = 0; i < (int)s.size(); i++) last[s[i] - 'a'] = i;

        for (int i = 0; i < (int)s.size(); i++) {
            char c = s[i];
            if (placed[c - 'a']) continue;

            while (!stack.empty() && stack.back() > c && last[stack.back() - 'a'] > i) {
                placed[stack.back() - 'a'] = false;
                stack.pop_back();
            }

            stack.push_back(c);
            placed[c - 'a'] = true;
        }

        return stack;
    }
};
```

```python
def remove_duplicate_letters(s: str) -> str:
    """
    @param s: input string
    @return:  smallest lexicographic result with each letter once
    """
    last = {ch: i for i, ch in enumerate(s)}
    placed = set()
    stack = []

    for i, ch in enumerate(s):
        if ch in placed:
            continue

        while stack and stack[-1] > ch and last[stack[-1]] > i:
            placed.remove(stack.pop())

        stack.append(ch)
        placed.add(ch)

    return "".join(stack)
```

```rust
impl Solution {
    /// @param s input string
    /// @return  smallest lexicographic result with each letter once
    pub fn remove_duplicate_letters(s: String) -> String {
        let bytes = s.as_bytes();
        let mut last = [0usize; 26];

        for (i, &b) in bytes.iter().enumerate() {
            last[(b - b'a') as usize] = i;
        }

        let mut in_stack = [false; 26];
        let mut stack: Vec<u8> = Vec::with_capacity(26);

        for (i, &b) in bytes.iter().enumerate() {
            let idx = (b - b'a') as usize;
            if in_stack[idx] {
                continue;
            }

            while stack.last().is_some_and(|&top| top > b && last[(top - b'a') as usize] > i) {
                if let Some(popped) = stack.pop() {
                    in_stack[(popped - b'a') as usize] = false;
                }
            }

            stack.push(b);
            in_stack[idx] = true;
        }

        stack.into_iter().map(char::from).collect()
    }
}
```

## Dry Run

**Input:** `s = "bcabc"`.

```
last: b=3, c=4, a=2
i=0 'b': push.  stack [b].  placed {b}
i=1 'c': top b < c -> no pop.  push.  [b,c].  {b,c}
i=2 'a': top c > a && last[c]=4 > 2 -> pop c.  top b > a && last[b]=3 > 2 -> pop b.
  stack [].  push a.  [a].  {a}
i=3 'b': top a < b -> push.  [a,b].  {a,b}
i=4 'c': push.  [a,b,c].

Output: "abc"
```

The pops at `i = 2` illustrate the core invariant: both `'c'` and `'b'` are lexicographically greater than `'a'` and appear again later (at indices 4 and 3). Popping them allows the result to begin with `'a'`, achieving the lexicographic minimum while preserving completeness.

## Complexity

**Time.** Each character is pushed and popped at most once:

$$
T(n) = O(n)
$$

**Space.** The stack and auxiliary arrays (bounded by the alphabet size $\Sigma = 26$, or $O(n)$ for an unbounded alphabet):

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Smallest Subsequence of Distinct Characters:** Identical problem statement and optimal solution.
- **Monotonic stack family** ([8.3](daily-temperatures.md), [8.5](largest-rectangle-in-histogram.md)): Shares the pop-while-dominated stack structure.
- **Interview follow-up:** *Why is popping valid only when `lastIndex[top] > i`?* Popping removes a letter from the tentative subsequence; if no later occurrence exists, that letter would be permanently omitted from the output. The last-occurrence table determines in $O(1)$ time whether deferring the character is feasible, which is what enables greedy lexicographic minimization.
