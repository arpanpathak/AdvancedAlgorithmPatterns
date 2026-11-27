# 8.18 Minimum Remove To Make Valid Parentheses

> **Source:** [`src/main/kotlin/stack/MinimumRemoveToMakeValidParentheses.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinimumRemoveToMakeValidParentheses.kt)
> **Pattern:** Mark-then-filter · **Core page**

## The Problem

Given a string `s` consisting of lowercase English letters and parentheses `'('` and `')'`, remove the **minimum** number of parentheses so that the remaining string is valid, and return any valid resulting string. A string is valid if it is empty or contains only lowercase letters, can be written as a concatenation `AB` of two valid strings, or can be written as `(A)` where `A` is a valid string. Lowercase letters must not be removed.

- Constraints: $1 \le n \le 10^5$; each character of `s` is `'('`, `')'`, or a lowercase English letter `'a'..'z'`.

## Examples

```
Input:  s = "lee(t(c)o)de)"
Output: "lee(t(c)o)de"
Explanation: The two '(' characters match the first two ')' characters, leaving
  the trailing ')' at index 12 unmatched. Removing that 1 ')' yields a valid
  string (other 1-removal strings such as "lee(t(co)de)" are also valid).

Input:  s = "a)b(c)d"
Output: "ab(c)d"
Explanation: The ')' at index 1 has no preceding '(' to match it. Removing it
  leaves "ab(c)d", where "(c)" is properly balanced.

Input:  s = "))(("
Output: ""
Explanation: The two leading ')' have no opening '(' to their left and the two
  trailing '(' have no closing ')' to their right. All 4 parentheses must be
  removed, producing the empty string "".
```

<figure>
<img src="../figures/ch08_minimum_remove_to_make_valid_parentheses.svg" alt="Minimum Remove To Make Valid Parentheses diagram"/>
</figure>

## Intuition: One Pass Marks Invalid Indices; a Second Pass Filters

Consider `s = "a)b(c)d"`. Scanning left to right, the `')'` at index `1` arrives with no preceding unmatched `'('`, so index `1` cannot belong to any valid pair and is marked for removal; `'('` at index `3` then pairs with `')'` at index `5`. Filtering out only index `1` yields `"ab(c)d"`. By contrast, enumerating subsets of parentheses to remove via backtracking or breadth-first search explores up to $2^n$ states for an $n$-character string (intractable at $n = 10^5$), and deleting characters in-place during a single pass degrades to $O(n^2)$ time because each deletion shifts the trailing suffix.

As established in [8.17](minimum-add-to-make-parentheses-valid.md), the exact set of parentheses that cannot participate in any valid matching consists of (1) every `')'` encountered when no unmatched `'('` is currently open, and (2) every `'('` that remains unclosed at the end of the string. Separating identification from reconstruction across two linear passes eliminates shifting overhead:

1. **Mark:** Maintain a stack of unmatched `'('` indices. Any `')'` encountered while the stack is empty is invalid and recorded in `toRemove`. After the scan, all indices remaining on the stack correspond to unmatched `'('` characters and are also added to `toRemove`.
2. **Filter:** Rebuild the string by emitting every character whose index is absent from `toRemove`.

```kotlin
val stack = mutableListOf<Int>()
val toRemove = mutableSetOf<Int>()

for (i in s.indices) {
    when {
        s[i] == '(' -> stack.add(i)
        s[i] == ')' && stack.isNotEmpty() -> stack.removeLast()
        s[i] == ')' && stack.isEmpty() -> toRemove.add(i)
    }
}
toRemove.addAll(stack)     // unmatched opens

return s.filterIndexed { i, _ -> i !in toRemove }
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Every index added to `toRemove` is provably unmatchable: stray `')'` indices have no preceding `'('`, and leftover `'('` indices on the stack have no following `')'`. Filtering out this exact set yields a valid string with the minimum possible number of deletions in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The stack must store *indices* rather than raw characters, because deleting an unmatched `'('` requires knowing its exact position in `s`. Forgetting to execute `toRemove.addAll(stack)` after the loop leaves trailing unclosed `'('` characters in the output (such as `"(("`).

</div>

Tracing `s = "a)b(c)d"` shows how index `1` is marked while indices `3` and `5` pair cleanly:

| Index `i` | `s[i]` | Action | `stack` | `toRemove` |
|---|---|---|---|---|
| 0 | `'a'` | Letter: skip | `[]` | `{}` |
| 1 | `')'` | Stack empty: mark `1` | `[]` | `{1}` |
| 2 | `'b'` | Letter: skip | `[]` | `{1}` |
| 3 | `'('` | Push `3` | `[3]` | `{1}` |
| 4 | `'c'` | Letter: skip | `[3]` | `{1}` |
| 5 | `')'` | Match and pop `3` | `[]` | `{1}` |
| 6 | `'d'` | Letter: skip | `[]` | `{1}` |

The filter pass omits index `1` and returns `"ab(c)d"`. This extends the [8.1](valid-parentheses.md) matching stack with exact positional filtering.

## Approach 1: Two-Pass Stack and Filter (Reference Implementation, Optimal)

```kotlin
class MinimumRemoveToMakeValidParentheses {
    /**
     * @param s input string
     * @return  minimal-removal valid string
     */
    fun minRemoveToMakeValid(s: String): String {
        val stack = mutableListOf<Int>()
        val toRemove = mutableSetOf<Int>()

        for (i in s.indices) {
            when {
                s[i] == '(' -> stack.add(i)
                s[i] == ')' && stack.isNotEmpty() -> stack.removeLast()
                s[i] == ')' && stack.isEmpty() -> toRemove.add(i)
                else -> continue
            }
        }
        toRemove.addAll(stack)     // unmatched opens

        return s.filterIndexed { i, _ -> i !in toRemove }
    }
}
```

```java
import java.util.*;

public class MinimumRemoveToMakeValidParentheses {
    /**
     * @param s input string
     * @return  minimal-removal valid string
     */
    public String minRemoveToMakeValid(String s) {
        Deque<Integer> stack = new ArrayDeque<>();
        Set<Integer> remove = new HashSet<>();

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == '(') stack.push(i);
            else if (c == ')') {
                if (stack.isEmpty()) remove.add(i);
                else stack.pop();
            }
        }
        remove.addAll(stack);     // unmatched opens

        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < s.length(); i++) {
            if (!remove.contains(i)) sb.append(s.charAt(i));
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>
#include <stack>
#include <unordered_set>

class MinimumRemoveToMakeValidParentheses {
public:
    /**
     * @param s input string
     * @return  minimal-removal valid string
     */
    std::string minRemoveToMakeValid(std::string s) {
        std::stack<int> stack;
        std::unordered_set<int> remove;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(') stack.push(i);
            else if (s[i] == ')') {
                if (stack.empty()) remove.insert(i);
                else stack.pop();
            }
        }

        while (!stack.empty()) { remove.insert(stack.top()); stack.pop(); }

        std::string result;

        for (int i = 0; i < (int)s.size(); i++) {
            if (!remove.count(i)) result += s[i];
        }

        return result;
    }
};
```

```python
def min_remove_to_make_valid(s: str) -> str:
    """
    @param s: input string
    @return:  minimal-removal valid string
    """
    stack = []
    to_remove = set()

    for i, ch in enumerate(s):
        if ch == "(":
            stack.append(i)
        elif ch == ")":
            if stack:
                stack.pop()
            else:
                to_remove.add(i)

    to_remove.update(stack)          # unmatched opens

    return "".join(ch for i, ch in enumerate(s) if i not in to_remove)
```

```rust
use std::collections::HashSet;

impl Solution {
    /// @param s input string
    /// @return  minimal-removal valid string
    pub fn min_remove_to_make_valid(s: String) -> String {
        let chars: Vec<char> = s.chars().collect();
        let mut stack: Vec<usize> = Vec::new();
        let mut remove: HashSet<usize> = HashSet::new();

        for (i, &ch) in chars.iter().enumerate() {
            match ch {
                '(' => stack.push(i),
                ')' if stack.pop().is_none() => {
                    remove.insert(i);
                }
                _ => {}
            }
        }
        remove.extend(stack); // unmatched opens

        chars
            .into_iter()
            .enumerate()
            .filter(|(i, _)| !remove.contains(i))
            .map(|(_, ch)| ch)
            .collect()
    }
}
```

## Dry Run

**Input:** `s = "lee(t(c)o)de)"`.

```
i=12 ')': stack empty -> toRemove {12}.
leftover opens: none.

filter: skip index 12 -> "lee(t(c)o)de" ✓

Input: "))((": ')':0 remove.  ')':1 remove.  '(':2 stack.  '(':3 stack.
toRemove {0,1} + {2,3} -> "" ✓
```

## Complexity

**Time.** Two linear passes over the string:

$$
T(n) = O(n)
$$

**Space.** The index stack and removal set store at most $n$ indices:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Minimum Add To Make Valid** ([8.17](minimum-add-to-make-parentheses-valid.md)): Counts insertions instead of performing deletions.
- **Valid Parentheses** ([8.1](valid-parentheses.md)): The foundational matching algorithm.
- **Interview follow-up:** "Why store positions rather than characters on the stack?" Deletion requires knowing *where* each unmatched parenthesis resides. An index stack paired with a removal set identifies the exact invalid positions so the filter pass reconstructs the string deterministically, whereas a character stack discards positional information.
