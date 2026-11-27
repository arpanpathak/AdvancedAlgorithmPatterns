# 8.17 Minimum Add To Make Parentheses Valid

> **Source:** [`src/main/kotlin/stack/MinimumAddtoMakeParenthesesValid.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/MinimumAddtoMakeParenthesesValid.kt)
> **Pattern:** Unmatched-counter balance · **Core page**

## The Problem

Given a string `s` consisting of parentheses `'('` and `')'`, return the minimum number of parentheses that must be inserted at any positions so that the resulting string is valid (every opening parenthesis is matched by a closing parenthesis in proper nesting order).

- Constraints: $1 \le n \le 1000$.

## Examples

```
Input:  s = "())"
Output: 1
Explanation: The prefix "()" is balanced, leaving one unmatched ')' at index 2.
  Inserting 1 '(' (for example, "(())") makes the string valid.

Input:  s = "((("
Output: 3
Explanation: All 3 opening '(' characters lack closing partners, so 3 ')'
  insertions are required (forming "((()))").

Input:  s = "()"
Output: 0
Explanation: Every '(' is already matched by a ')', so 0 insertions are needed.
```

<figure>
<img src="../figures/ch08_minimum_add_to_make_parentheses_valid.svg" alt="Minimum Add To Make Parentheses Valid diagram"/>
</figure>

## Intuition: Count Unmatched Opens and Stray Closes

Computing only the global difference `|count('(') - count(')')|` fails because order matters: on `s = "))(("`, the counts of `'('` and `')'` are equal (difference `0`), yet zero pairs can match, requiring `4` insertions. Repeatedly erasing `"()"` pairs from the string until nothing can be cancelled works but degrades to $O(n^2)$ time on nested strings.

Because only one delimiter type exists (`'('` and `')'`), every entry on a matching stack is identical (`'('`). Two quantities capture the exact deficit state: `open` (equivalently `stack.size`) tracks unmatched `'('` characters awaiting a future `')'`, and `minCount` (or `stray`) tracks unmatched `')'` characters that arrived when no `'('` was available:

```kotlin
s.forEach { ch ->
    when (ch) {
        '(' -> stack.add(ch)                       // or open++
        ')' -> if (stack.isNotEmpty() && stack.last() == '(') stack.removeLast()
               else minCount++                     // stray close
    }
}
return minCount + stack.size
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Every stray `')'` encountered with zero pending `'('` requires one inserted `'('` to its left, and every unmatched `'('` remaining at the end of the scan requires one inserted `')'` to its right. Because these two deficits can never cancel each other, the minimum insertion count is exactly `stray + open`.

</div>

<div class="callout warn">
<span class="label">Warning</span>

A single signed balance variable `balance` cannot replace the two counters: allowing `balance` to go negative and later return to zero would let a subsequent `'('` cancel an earlier `')'` (as in `")("`), which is invalid. Whenever `open == 0` on a `')'`, `open` must stay `0` while `stray` increments.

</div>

Tracing `s = "()))(("` illustrates how both deficits accumulate independently:

| Index | Char | Action | `open` (`stack.size`) | `stray` (`minCount`) |
|---|---|---|---|---|
| 0 | `'('` | Push `'('` | `1` | `0` |
| 1 | `')'` | Match and pop `'('` | `0` | `0` |
| 2 | `')'` | Empty stack: increment `stray` | `0` | `1` |
| 3 | `')'` | Empty stack: increment `stray` | `0` | `2` |
| 4 | `'('` | Push `'('` | `1` | `2` |
| 5 | `'('` | Push `'('` | `2` | `2` |

At termination, `stray + open = 2 + 2 = 4`. This extends the boolean validity check in [8.1](valid-parentheses.md) to an exact minimum-deficit count.

## Approach 1: Stack (Reference Implementation)

Push each `'('` onto a stack, pop when a matching `')'` arrives, and increment a stray counter whenever `')'` encounters an empty stack. The result is the stray count plus the final stack size.

## Approach 2: Two Counters ($O(1)$ Space)

Increment `open` on `'('`. On `')'`, decrement `open` if it is positive; otherwise increment `stray`. The result is `open + stray`, preserving the exact state of the stack without allocating a container.

```kotlin
class MinimumAddtoMakeParenthesesValid {
    /**
     * @param s parentheses string
     * @return  min insertions to make it valid
     */
    fun minAddToMakeValid(s: String): Int {
        var minCount = 0
        val stack = mutableListOf<Char>()

        s.forEach { ch ->
            when (ch) {
                '(' -> stack.add(ch)
                ')' -> if (stack.isNotEmpty() && stack.last() == '(') {
                    stack.removeLast()
                } else {
                    minCount++
                }
            }
        }
        return minCount + stack.size
    }
}
```

```java
public class MinimumAddToMakeParenthesesValid {
    /**
     * @param s parentheses string
     * @return  min insertions to make it valid
     */
    public int minAddToMakeValid(String s) {
        int open = 0, stray = 0;

        for (char c : s.toCharArray()) {
            if (c == '(') open++;
            else if (open > 0) open--;
            else stray++;
        }

        return open + stray;
    }
}
```

```cpp
class MinimumAddToMakeParenthesesValid {
public:
    /**
     * @param s parentheses string
     * @return  min insertions to make it valid
     */
    int minAddToMakeValid(std::string s) {
        int open = 0, stray = 0;

        for (char c : s) {
            if (c == '(') open++;
            else if (open > 0) open--;
            else stray++;
        }

        return open + stray;
    }
};
```

```python
def min_add_to_make_valid(s: str) -> int:
    """
    @param s: parentheses string
    @return:  min insertions to make it valid
    """
    open_ = stray = 0

    for ch in s:
        if ch == "(":
            open_ += 1
        elif open_ > 0:
            open_ -= 1
        else:
            stray += 1

    return open_ + stray
```

```rust
impl Solution {
    /// @param s parentheses string
    /// @return  min insertions to make it valid
    pub fn min_add_to_make_valid(s: String) -> i32 {
        let (mut open, mut stray) = (0, 0);

        for ch in s.chars() {
            match ch {
                '(' => open += 1,
                ')' if open > 0 => open -= 1,
                ')' => stray += 1,
                _ => {}
            }
        }
        open + stray
    }
}
```

## Reading the Code: Execution Trace

```kotlin
var minCount = 0
val stack = mutableListOf<Char>()
s.forEach { ch ->
    when (ch) {
        '(' -> stack.add(ch)
        ')' -> if (stack.isNotEmpty() && stack.last() == '(') {
            stack.removeLast()
        } else {
            minCount++
        }
    }
}
return minCount + stack.size
```

Scanning left to right classifies every character into one of three categories: an **opening parenthesis** waiting for a match, a **closing parenthesis** that cancels the most recent open, or a **stray closing parenthesis** with no preceding open to match. Each unmatched open requires one inserted `')'`, and each stray close requires one inserted `'('`, so the minimum insertions equal the sum of the two remaining counts.

- **`'(' -> stack.add(ch)`:** Pushes an opening parenthesis onto the stack, recording that it requires a matching close. The stack depth equals the number of currently unmatched opens.
- **`')'` with a matching open on top (`stack.last() == '('`) -> `removeLast()`:** Cancels the most recent open. Retaining a stack rather than a single integer counter generalizes directly to multi-bracket alphabets where mismatches such as `"(]"` must be detected.
- **`')'` with an empty stack or non-`'('` top -> `minCount++`:** Records a *stray* close. Because no unmatched open precedes it, it cannot be paired with any earlier character and requires its own inserted `'('`.
- **`minCount + stack.size`:** Computes the total deficit. Here `stack.size` counts unmatched opens (each needing one inserted `')'`), and `minCount` counts stray closes (each needing one inserted `'('`). Every insertion resolves exactly one deficit, making the sum both necessary and sufficient.

For `"())"`: `'('` yields stack `[ ( ]`; the first `')'` matches and leaves stack `[ ]`; the second `')'` sees an empty stack and increments `minCount` to `1`. The result is `1 + 0 = 1`. For `"((("`: the stack grows to depth 3 with zero strays, yielding `0 + 3 = 3`.

## Dry Run

**Input:** `s = "())"`.

```
'(': open=1.  ')': open=0.  ')': open==0 -> stray=1.
Output: 1 + 0 = 1 ✓

Input: "(((": open=3.  Output: 3 + 0 = 3 ✓
Input: ")(": ')': stray=1.  '(': open=1.  Output: 1 + 1 = 2 ✓  (need "()"+"()" or "()()" inserted)
```

## Complexity

**Time.** A single linear pass over the string:

$$
T(n) = O(n)
$$

**Space.** $O(1)$ with two counters, or $O(n)$ with an explicit stack:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Minimum Remove To Make Valid** ([8.18](minimum-remove-to-make-valid-parentheses.md)): Removes unmatched parentheses rather than inserting pairs, requiring index tracking.
- **Valid Parentheses** ([8.1](valid-parentheses.md)): The foundational matching check.
- **Interview follow-up:** "Why do the two counters never overcount?" Each `'('` is either matched later (decrementing `open`) or left unmatched at the end of the scan; each stray `')'` is counted once at the position where it appears. Every insertion eliminates exactly one deficit, so the sum is both necessary and sufficient.
