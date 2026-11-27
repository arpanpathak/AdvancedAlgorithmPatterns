# 8.24 Remove Stars From String

> **Source:** [`src/main/kotlin/stack/RemoveStarsFromString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/RemoveStarsFromString.kt)
> **Pattern:** Stack-based character erasure · **Core page**

## The Problem

Given a string `s` containing lowercase letters and `'*'` characters, each `'*'` removes both itself and the closest non-star character to its left. Return the resulting string after all stars have been processed.

- Constraints: $1 \le n \le 10^5$.

## Examples

```
Input:  s = "leet**cod*e"
Output: "lecoe"
Explanation:
  First '*' removes 't' -> "lee*cod*e".
  Second '*' removes 'e' -> "lecod*e".
  Third '*' removes 'd' -> "lecoe".

Input:  s = "erase*****"
Output: ""
Explanation: Each of the five '*' characters deletes the closest remaining letter
  to its left ('e', 's', 'a', 'r', 'e'), leaving the empty string "".
```

<figure>
<img src="../figures/ch08_remove_stars_from_string.svg" alt="Remove Stars From String diagram"/>
</figure>

## Intuition: Push Characters and Pop on Each Star

Consider `s = "leet**cod*e"`. Typing `'l'`, `'e'`, `'e'`, `'t'` builds `"leet"` on the stack; the two consecutive `'*'` characters act like two backspace presses, popping `'t'` and then `'e'` to leave `"le"`; typing `'c'`, `'o'`, `'d'` gives `"lecod"`, the next `'*'` pops `'d'`, and `'e'` finishes `"lecoe"`. By contrast, repeatedly scanning an $n$-character string to locate the first `'*'` and deleting both it and its immediate left neighbor via string slicing shifts up to $O(n)$ characters per star, degrading to $O(n^2)$ time when $n = 10^5$ (for example, $n/2$ letters followed by $n/2$ stars).

Because every `'*'` deletes the most recently typed surviving character, LIFO ordering means a character stack maintains the exact surviving prefix at every index. Scanning left to right, push every non-star character onto the stack and pop the top element whenever `'*'` is encountered:

```kotlin
val stack = mutableListOf<Char>()

for (ch in s) {
    if (ch == '*' && stack.isNotEmpty()) stack.removeLast()
    else if (ch != '*') stack.add(ch)
}
return stack.joinToString("")
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Each `'*'` removes the closest surviving non-star character to its left, which is always the current top of the stack. Because every character is pushed at most once and popped at most once, the stack-as-builder sweep runs in $O(n)$ time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Guarding the pop with `stack.isNotEmpty()` prevents an underflow exception on inputs that might contain leading or excess stars. In Java, C++, and Rust, using a mutable `StringBuilder`, `std::string`, or `String` directly as the stack avoids a second copy when constructing the return value.

</div>

Tracing `s = "leet**cod*e"` illustrates how consecutive stars erase in LIFO order:

| Index | Character | Action | Stack After Step |
|---|---|---|---|
| `0..3` | `'l','e','e','t'` | Push 4 letters | `"leet"` |
| `4` | `'*'` | Pop `'t'` | `"lee"` |
| `5` | `'*'` | Pop `'e'` | `"le"` |
| `6..8` | `'c','o','d'` | Push 3 letters | `"lecod"` |
| `9` | `'*'` | Pop `'d'` | `"leco"` |
| `10` | `'e'` | Push `'e'` | `"lecoe"` |

After the single pass completes, the stack contents form the final string `"lecoe"`.

## Approach 1: Stack Erasure (Optimal)

Use a dynamic character buffer as a stack, pushing ordinary characters and popping the most recent surviving character on each `'*'`.

```kotlin
class RemoveStarsFromString {
    /**
     * @param s input string
     * @return  star-processed string
     */
    fun removeStars(s: String): String {
        val stack = mutableListOf<Char>()

        for (ch in s) {
            if (ch == '*' && stack.isNotEmpty()) stack.removeLast()
            else if (ch != '*') stack.add(ch)
        }
        return stack.joinToString("")
    }
}
```

```java
public class RemoveStarsFromString {
    /**
     * @param s input string
     * @return  star-processed string
     */
    public String removeStars(String s) {
        StringBuilder sb = new StringBuilder();

        for (char ch : s.toCharArray()) {
            if (ch == '*') {
                if (sb.length() > 0) sb.setLength(sb.length() - 1);
            } else {
                sb.append(ch);
            }
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>

class RemoveStarsFromString {
public:
    /**
     * @param s input string
     * @return  star-processed string
     */
    std::string removeStars(std::string s) {
        std::string result;

        for (char ch : s) {
            if (ch == '*') {
                if (!result.empty()) result.pop_back();
            } else {
                result += ch;
            }
        }

        return result;
    }
};
```

```python
def remove_stars(s: str) -> str:
    """
    @param s: input string
    @return:  star-processed string
    """
    stack = []

    for ch in s:
        if ch == "*":
            if stack:
                stack.pop()
        else:
            stack.append(ch)

    return "".join(stack)
```

```rust
impl Solution {
    /// @param s input string
    /// @return  star-processed string
    pub fn remove_stars(s: String) -> String {
        let mut result = String::with_capacity(s.len());

        for ch in s.chars() {
            if ch == '*' {
                result.pop();
            } else {
                result.push(ch);
            }
        }

        result
    }
}
```

## Mechanism Analysis

```kotlin
val stack = mutableListOf<Char>()
for (ch in s) {
    if (ch == '*' && stack.isNotEmpty()) stack.removeLast()
    else if (ch != '*') stack.add(ch)
}
return stack.joinToString("")
```

Each star removes the nearest surviving non-star character to its left. Because the most recently retained character always resides at the top of a LIFO stack, that deletion reduces to a single `pop` operation.

- **Pushing ordinary characters (`stack.add(ch)`):** As the scan advances left to right, the top of the stack always holds the nearest surviving non-star character for any subsequent position.
- **Erasing on `'*'` (`stack.removeLast()`):** Each star removes the current top of the stack in $O(1)$ time. The `stack.isNotEmpty()` guard safely ignores any leading star that has no preceding character to erase.
- **Handling non-adjacent erasures:** In `"le**t"`, the first star erases `'e'` and the second star erases `'l'` two positions away. A stack tracks the exact set of surviving characters in order without scanning backward across deleted positions.
- **Reconstructing the output (`joinToString("")`):** Because insertions and deletions occur exclusively at the right end, the remaining stack elements are already in final left-to-right order and require no reversal.

## Dry Run

**Input:** `s = "leet**cod*e"`.

```
push l, e, e, t -> '*' pops t -> '*' pops e -> push c, o, d -> '*' pops d -> push e
Stack: [l, e, c, o, e]
Output: "lecoe"
```

## Complexity

**Time.** Single linear pass with $O(1)$ stack operations per character:

$$
T(n) = O(n)
$$

**Space.** The stack stores at most $n$ surviving characters:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Remove All Adjacent Duplicates** ([8.16](remove-all-adjacent-duplicates.md)): Cancels matching adjacent pairs using the same stack-erasure pattern.
- **Interview follow-up:** *Why is a stack preferred over a direct index-based scan?* Successive stars can erase characters arbitrarily far to the left once intervening characters are removed. A stack maintains the exact nearest-survivor invariant in $O(1)$ amortized time per operation.
