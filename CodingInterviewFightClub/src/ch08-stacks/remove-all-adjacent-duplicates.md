# 8.16 Remove All Adjacent Duplicates In String

> **Source:** [`src/main/kotlin/string/stack/RemoveAllAdjacentDuplicatesInString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/stack/RemoveAllAdjacentDuplicatesInString.kt)
> **Pattern:** Stack-as-builder · **Core page**

## The Problem

Given a string `s` consisting of lowercase English letters, repeatedly choose two adjacent equal characters and delete both of them until no adjacent equal pairs remain. Return the final string after all such duplicate removals have been performed. The resulting string is guaranteed to be unique regardless of the order in which pairs are removed.

- Constraints: $1 \le n \le 10^5$; `s` consists of lowercase English letters `'a'..'z'`.

## Examples

```
Input:  s = "abbaca"
Output: "ca"
Explanation: Removing the adjacent pair "bb" leaves "aaca". Next, the two 'a'
  characters become adjacent; removing "aa" leaves "ca", which has no adjacent
  equal characters.

Input:  s = "azxxzy"
Output: "ay"
Explanation: Removing "xx" yields "azzy"; removing the newly adjacent "zz"
  yields "ay", where no further removals are possible.
```

<figure>
<img src="../figures/ch08_remove_all_adjacent_duplicates.svg" alt="Remove All Adjacent Duplicates In String diagram"/>
</figure>

## Intuition: The Stack Top Represents the Previous Surviving Character

Consider `s = "abbaca"`. Reading left to right, `'a'` and `'b'` enter the surviving prefix `['a', 'b']`. When the second `'b'` arrives, it matches the top `'b'` and pops it, immediately exposing `'a'` at the top of the stack; the very next input character `'a'` then matches that exposed `'a'` and pops it as well, leaving `[]`, after which `'c'` and `'a'` remain as `"ca"`. By contrast, repeatedly scanning an $n$-character string and deleting adjacent equal pairs via string slicing requires up to $n/2$ passes on nested palindromes such as `"abccba"`, degrading to $O(n^2)$ time because each removal shifts the suffix and forces a fresh scan.

Because pair cancellation is confluent (the final reduced string is independent of the order in which adjacent pairs are deleted), maintaining the reduced prefix on a stack resolves cascading cancellations in a single pass. Scanning left to right, if the incoming character equals the stack top, the pair cancels and the top is popped; otherwise, the character is pushed:

```kotlin
s.forEach { ch ->
    when {
        stack.isNotEmpty() && stack.last() == ch -> stack.removeLast()
        else -> stack.add(ch)
    }
}
return stack.joinToString("")
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Popping a matched pair immediately exposes the preceding surviving character at the top of the stack, so the very next input character compares against its newly adjacent neighbor in $O(1)$ time without rescanning.

</div>

<div class="callout warn">
<span class="label">Warning</span>

The problem deletes pairs of *two* adjacent identical characters, not entire runs of three or more. For `"aaa"`, the first two `'a'` characters cancel, leaving the third `'a'` on the stack; a `while` loop that strips all matching characters would produce an incorrect empty result.

</div>

Tracing `s = "abbaca"` shows the cascading cancellation of `"bb"` followed by `"aa"`:

| Index | Character | Comparison Against Top | Action | Stack After Step |
|---|---|---|---|---|
| 0 | `'a'` | Empty | Push `'a'` | `['a']` |
| 1 | `'b'` | `'b' != 'a'` | Push `'b'` | `['a', 'b']` |
| 2 | `'b'` | `'b' == 'b'` | Pop `'b'` | `['a']` |
| 3 | `'a'` | `'a' == 'a'` | Pop `'a'` | `[]` |
| 4 | `'c'` | Empty | Push `'c'` | `['c']` |
| 5 | `'a'` | `'a' != 'c'` | Push `'a'` | `['c', 'a']` (`"ca"`) |

Because every character is pushed at most once and popped at most once, the stack-as-builder sweep runs in $O(n)$ time and $O(n)$ space.

## Approach 1: Repeated String Replacement ($O(n^2)$)

Repeatedly scan the string and remove adjacent equal pairs until a full pass makes no changes. This is correct but requires quadratic time in the worst case.

## Approach 2: Stack Builder (Reference Implementation, Optimal)

```kotlin
class RemoveAllAdjacentDuplicatesInString {
    /**
     * @param s input string
     * @return  string after removing adjacent equal pairs
     */
    fun removeDuplicates(s: String): String {
        val stack = ArrayDeque<Char>()

        s.forEach { ch ->
            when {
                stack.isNotEmpty() && stack.last() == ch -> stack.removeLast()
                else -> stack.add(ch)
            }
        }
        return stack.joinToString("")
    }
}
```

```java
import java.util.*;

public class RemoveAllAdjacentDuplicatesInString {
    /**
     * @param s input string
     * @return  string after removing adjacent equal pairs
     */
    public String removeDuplicates(String s) {
        Deque<Character> stack = new ArrayDeque<>();

        for (char c : s.toCharArray()) {
            if (!stack.isEmpty() && stack.peek() == c) stack.pop();
            else stack.push(c);
        }

        StringBuilder sb = new StringBuilder();

        for (char c : stack) sb.append(c);
        return sb.reverse().toString();
    }
}
```

```cpp
#include <string>

class RemoveAllAdjacentDuplicatesInString {
public:
    /**
     * @param s input string
     * @return  string after removing adjacent equal pairs
     */
    std::string removeDuplicates(std::string s) {
        std::string stack;

        for (char c : s) {
            if (!stack.empty() && stack.back() == c) stack.pop_back();
            else stack.push_back(c);
        }

        return stack;
    }
};
```

```python
def remove_duplicates(s: str) -> str:
    """
    @param s: input string
    @return:  string after removing adjacent equal pairs
    """
    stack = []

    for ch in s:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)

    return "".join(stack)
```

```rust
impl Solution {
    /// @param s input string
    /// @return  string after removing adjacent equal pairs
    pub fn remove_duplicates(s: String) -> String {
        let mut stack: Vec<char> = Vec::new();

        for ch in s.chars() {
            if stack.last() == Some(&ch) {
                stack.pop();
            } else {
                stack.push(ch);
            }
        }

        stack.into_iter().collect()
    }
}
```

## Dry Run

**Input:** `s = "abbaca"`.

```
'a': stack [a]
'b': stack [a,b]
'b': top == b -> pop.  stack [a]
'a': top == a -> pop.  stack []        (the new pair exposed by the bb removal)
'c': stack [c]
'a': stack [c,a]

Output: "ca" ✓
```

The cascade occurs immediately: removing `"bb"` exposes `'a'` at the top of the stack, which the next `'a'` pops. Because the stack top after a pop is always the *new* neighbor, cascading cancellations require no extra passes. In languages with mutable strings (such as C++ `std::string`), the stack serves directly as the output buffer.

## Complexity

**Time.** One linear pass over the string:

$$
T(n) = O(n)
$$

**Space.** The stack stores at most $n$ characters:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Remove All Adjacent Duplicates II:** Generalizes pair removal to $k$ consecutive identical characters by storing `(character, count)` pairs on the stack.
- **Valid Parentheses** ([8.1](valid-parentheses.md)): The matching-stack counterpart with distinct opening and closing tokens.
- **Interview follow-up:** "Why does a single pass handle cascading removals?" The stack invariant maintains the fully reduced prefix seen so far. After each pop, the stack already reflects the post-removal state, so the next character compares against the exact surviving neighbor and any cascade resolves in the very next step.
