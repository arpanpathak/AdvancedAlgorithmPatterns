# 8.7 Remove K Digits

> **Source:** [`src/main/kotlin/stack/RemoveKDigits.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/RemoveKDigits.kt)
> **Pattern:** Monotonic stack with greedy deletion · **Core page**

## The Problem

Given a non-negative integer represented as a string `num` (without leading zeros) and an integer `k`, remove `k` digits from `num` so that the remaining number is the **smallest possible**. Return the result as a string without leading zeros (or `"0"` if no digits remain).

- Constraints: $1 \le n \le 10^5$; $0 \le k \le n$.

## Examples

```
Input:  num = "1432219", k = 3
Output: "1219"
Explanation: Removing the three digits '4', '3', and '2' (indices 1, 2, 3) leaves
  "1219", which is the smallest 4-digit integer obtainable while preserving order.

Input:  num = "10200", k = 1
Output: "200"
Explanation: Removing the leading '1' leaves "0200"; stripping leading zeros
  produces "200".

Input:  num = "10", k = 2
Output: "0"
Explanation: Removing all 2 digits leaves an empty sequence, which represents "0".
```

<figure>
<img src="../figures/ch08_remove_k_digits.svg" alt="Remove K Digits diagram"/>
</figure>

## Intuition: Eliminating High-Order Peaks

Consider `num = "1432219"` with `k = 1`. Deleting the globally largest digit `'9'` leaves `"143221"`, whereas deleting the earlier peak `'4'` (which is followed by the smaller digit `'3'`) leaves `"132219"`, a strictly smaller number. Because leftmost digits carry exponentially greater positional weight in base 10, replacing an earlier digit with a smaller neighbor always outweighs any change further right. Enumerating all $\binom{n}{k}$ subsets of $k$ digits to remove from an $n$-digit string is exponential in $n$, and greedily deleting the $k$ globally largest digits fails whenever a larger digit sits in a lower-order place.

This positional dominance yields a greedy exchange invariant: scanning left to right, whenever the incoming digit is strictly smaller than the preceding kept digit and deletions remain, popping the preceding kept digit strictly decreases the resulting $(n - k)$-digit number. Enforcing this rule maintains a **monotonic non-decreasing stack** of kept digits, where each incoming digit pops all strictly larger digits above it up to the budget of `k` total deletions.

<div class="callout keyidea">
<span class="label">Key idea</span>

Minimizing the numeric value of an $(n - k)$-digit subsequence is equivalent to minimizing its lexicographical prefix from left to right. A monotonic non-decreasing stack greedily eliminates every local peak `stack.top > digit` as early as possible in $O(n)$ amortized time.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Three post-processing invariants are required after the linear scan: (1) if the input ends in a non-decreasing run (such as `"12345"`), `remaining > 0` deletions remain unused and must be trimmed from the right end; (2) leading `'0'` characters created by deleting high-order digits (such as `"10200"` becoming `"0200"`) must be stripped; and (3) if stripping leaves an empty string, `"0"` must be returned.

</div>

Tracing `num = "1432219"` with `k = 3` shows how the three deletions eliminate the leftmost peaks `4`, `3`, and `2`:

| Index | Digit | Pops (`top > digit` and `rem > 0`) | `remaining` | Stack After Push |
|---|---|---|---|---|
| 0 | `'1'` | None | `3` | `['1']` |
| 1 | `'4'` | None | `3` | `['1', '4']` |
| 2 | `'3'` | Pop `'4'` | `2` | `['1', '3']` |
| 3 | `'2'` | Pop `'3'` | `1` | `['1', '2']` |
| 4 | `'2'` | None (`'2'` is not `> '2'`) | `1` | `['1', '2', '2']` |
| 5 | `'1'` | Pop `'2'` | `0` | `['1', '2', '1']` |
| 6 | `'9'` | None (`remaining == 0`) | `0` | `['1', '2', '1', '9']` |

Joining the stack produces `"1219"`, which requires no tail trimming or leading-zero stripping. The loop structure mirrors [8.3](daily-temperatures.md) and [8.5](largest-rectangle-in-histogram.md), storing digits rather than indices under a budgeted increasing invariant.

## Approach 1: Exhaustive Combination Search ($O(\binom{n}{k})$)

Enumerating all $\binom{n}{k}$ subsets of digits to remove and comparing the resulting strings is exponential in $n$ and intractable for $n = 10^5$.

## Approach 2: Monotonic Stack (Optimal)

Maintain a stack of kept digits in non-decreasing order, popping while `remaining > 0` and the top digit exceeds the current digit, then apply the three post-processing steps.

```kotlin
class RemoveKDigits {
    /**
     * @param num digit string (no leading zeros)
     * @param k   how many digits to remove
     * @return    smallest number obtainable after removing k digits
     */
    fun removeKdigits(num: String, k: Int): String {
        if (k >= num.length) return "0"

        val stack = ArrayDeque<Char>()
        var remaining = k

        for (digit in num) {
            // Pop larger kept digits while a smaller digit can replace them
            while (remaining > 0 && stack.isNotEmpty() && stack.last() > digit) {
                --remaining
                stack.removeLast()
            }
            stack.addLast(digit)
        }

        return stack.joinToString("")
            .dropLast(remaining)               // increasing tail: trim from the end
            .dropWhile { it == '0' }           // strip leading zeros
            .ifEmpty { "0" }                   // everything removed
    }
}
```

```java
import java.util.*;

public class RemoveKDigits {
    /**
     * @param num digit string (no leading zeros)
     * @param k   how many digits to remove
     * @return    smallest number obtainable after removing k digits
     */
    public String removeKdigits(String num, int k) {
        if (k >= num.length()) return "0";

        Deque<Character> stack = new ArrayDeque<>();
        int remaining = k;

        for (char c : num.toCharArray()) {
            while (remaining > 0 && !stack.isEmpty() && stack.peek() > c) {
                remaining--;                   // pop larger kept digits
                stack.pop();
            }
            stack.push(c);
        }

        StringBuilder sb = new StringBuilder();

        while (!stack.isEmpty()) sb.append(stack.pollLast());   // stack is reversed
        String s = sb.toString();

        if (remaining > 0) s = s.substring(0, s.length() - remaining);  // trim increasing tail
        s = s.replaceFirst("^0+", "");         // strip leading zeros
        return s.isEmpty() ? "0" : s;
    }
}
```

```cpp
#include <deque>
#include <string>

class RemoveKDigits {
public:
    /**
     * @param num digit string (no leading zeros)
     * @param k   how many digits to remove
     * @return    smallest number obtainable after removing k digits
     */
    std::string removeKdigits(std::string num, int k) {
        if (k >= (int)num.size()) return "0";

        std::string st;                        // kept digits; increasing invariant
        int remaining = k;

        for (char c : num) {
            while (remaining > 0 && !st.empty() && st.back() > c) {
                remaining--;                   // pop larger kept digits
                st.pop_back();
            }
            st.push_back(c);
        }

        if (remaining > 0) st.resize(st.size() - remaining);   // trim increasing tail

        int start = 0;

        while (start < (int)st.size() && st[start] == '0') start++;  // strip leading zeros
        std::string result = st.substr(start);
        return result.empty() ? "0" : result;
    }
};
```

```python
def remove_kdigits(num: str, k: int) -> str:
    """
    @param num: digit string (no leading zeros)
    @param k:   how many digits to remove
    @return:    smallest number obtainable after removing k digits
    """
    if k >= len(num):
        return "0"

    stack = []                               # kept digits; increasing invariant
    remaining = k

    for c in num:
        while remaining > 0 and stack and stack[-1] > c:
            remaining -= 1                   # pop larger kept digits
            stack.pop()
        stack.append(c)

    if remaining > 0:                        # trim increasing tail
        stack = stack[:-remaining]

    return "".join(stack).lstrip("0") or "0"
```

```rust
impl Solution {
    /// @param num digit string (no leading zeros)
    /// @param k   how many digits to remove
    /// @return    smallest number obtainable after removing k digits
    pub fn remove_kdigits(num: String, k: i32) -> String {
        let mut remaining = k as usize;
        if remaining >= num.len() {
            return "0".to_string();
        }

        let mut stack: Vec<char> = Vec::with_capacity(num.len());

        for c in num.chars() {
            while remaining > 0 && stack.last().is_some_and(|&top| top > c) {
                stack.pop();
                remaining -= 1;
            }
            stack.push(c);
        }

        stack.truncate(stack.len().saturating_sub(remaining));

        let result: String = stack.into_iter().skip_while(|&c| c == '0').collect();
        if result.is_empty() { "0".to_string() } else { result }
    }
}
```

## Dry Run

**Input:** `num = "1432219"`, `k = 3`.

```
stack = [], remaining = 3
'1' -> push.                                        stack=[1]
'4' -> 4 > 1 (invariant holds). push 4.             stack=[1,4]
'3' -> 4 > 3 -> pop 4 (rem=2). 1 <= 3. push 3.      stack=[1,3]
'2' -> 3 > 2 -> pop 3 (rem=1). 1 <= 2. push 2.      stack=[1,2]
'2' -> 2 == 2 (equal kept). push 2.                 stack=[1,2,2]
'1' -> 2 > 1 -> pop 2 (rem=0). rem=0 stops pops.    stack=[1,2]
       push 1.                                      stack=[1,2,1]
'9' -> push 9.                                      stack=[1,2,1,9]

Output: "1219"  (popped digits: 4, 3, 2)
```

**Leading-zero case:** `num = "10200"`, `k = 1`.

```
'1' -> push.                                stack=[1]
'0' -> 1 > 0 -> pop 1 (rem=0). push 0.      stack=[0]
'2','0','0' -> rem=0, push all.             stack=[0,2,0,0]
trim: none. strip leading zeros -> "200"
```

**Correctness by exchange argument.** At every pop, a smaller digit replaces a strictly larger digit in a more significant position. Because all resulting numbers have the same length $n - k$, reducing the leftmost possible position strictly decreases the numeric value regardless of subsequent digits. Applying this greedy step left to right up to $k$ times produces the global minimum.

## Complexity

**Time.** Each digit is pushed once and popped at most once:

$$
T(n) = O(n)
$$

**Space.** The stack holds at most $n$ digits:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Remove Duplicate Letters / Smallest Subsequence of Distinct Characters** ([`src/main/kotlin/stack/RemoveDuplicateLetters.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/RemoveDuplicateLetters.kt)): Applies the same monotonic increasing stack greedy strategy with an additional uniqueness constraint guarded by last-occurrence indices.
- **Sum of Subarray Minimums** ([`src/main/kotlin/stack/SumOfSubArrayMinimum.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SumOfSubArrayMinimum.kt)): Uses the increasing-stack invariant to count subarray contributions rather than minimizing a single string.
- **Interview follow-up:** *Why must the stack invariant be increasing rather than decreasing?* A decreasing stack retains larger digits in the most significant positions, maximizing rather than minimizing the value. An increasing invariant guarantees that every kept digit is no larger than the digit following it, so trimming unused deletions from the right end also removes the largest remaining digits.
