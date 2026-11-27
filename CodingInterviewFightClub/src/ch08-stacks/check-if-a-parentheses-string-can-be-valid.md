# 8.22 Check If A Parentheses String Can Be Valid

> **Source**: [`src/main/kotlin/string/CheckifaParenthesesStringCanBeValid.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/CheckifaParenthesesStringCanBeValid.kt)
> **Pattern**: balance-range sweep · **Core page**

## The Problem

Given a parentheses string `s` of length $n$ consisting of `'('` and `')'` together with a binary string `locked` of the same length, determine whether `s` can be transformed into a valid balanced parentheses string. For each index $i$, `locked[i] == '1'` fixes `s[i]` so that it cannot be changed, whereas `locked[i] == '0'` marks position $i$ as flexible, allowing `s[i]` to be assigned either `'('` or `')'`. A parentheses string is valid if it is empty, is a concatenation of valid strings, or wraps a valid string inside a matching pair of `'('` and `')'`.

- Constraints: $1 \le n \le 10^5$; `s.length == locked.length`.

## Examples

```
Input:  s = "))()))", locked = "010100"
Output: true
Explanation: Indices 1 and 3 are locked as ')'. Setting unlocked indices 0, 2, 4
  to '(' and index 5 to ')' yields "()()()", which is balanced.

Input:  s = "()()", locked = "0000"
Output: true
Explanation: The string is already balanced and requires no changes.

Input:  s = ")", locked = "0"
Output: false
Explanation: The string has odd length 1, so no assignment of '(' or ')' can
  produce a balanced string.
```

<figure>
<img src="../figures/ch08_check_if_a_parentheses_string_can_be_valid.svg" alt="Check If A Parentheses String Can Be Valid diagram"/>
</figure>

## Intuition: Prefix Balance as a Feasible Interval

Consider `s = "))()))"` with `locked = "010100"`. At index `0` (`locked[0] == '0'`), assigning `'('` gives a prefix balance of `+1` (assigning `')'` would drop to `-1`, which is invalid). At index `1` (`locked[1] == '1'`, `')'`), the locked closer forces the balance down by `1` to `0`. Continuing this way, the unlocked positions keep the balance from ever dipping below `0` from the left and from ever leaving unclosed `'('` characters from the right, allowing a valid assignment such as `"()(())"`. Testing all $2^f$ assignments across $f$ unlocked positions is exponential and infeasible when $n = 10^5$, and dynamic programming over `(index, balance)` states still takes $O(n^2)$ time and space.

In a fixed parentheses string, each prefix has a single scalar open-parenthesis balance. When flexible positions are introduced, the set of achievable balances at any prefix forms a contiguous interval `[minOpen, maxOpen]` whose reachable values share the same parity as the prefix length. A locked `'('` increments both endpoints by one, a locked `')'` decrements both endpoints by one, and a flexible character widens the interval by decrementing `minOpen` (when assigned `')'`) and incrementing `maxOpen` (when assigned `'('`). Consequently, an odd-length string can immediately be rejected because a balanced string must contain an equal number of opening and closing parentheses.

```kotlin
if (s.length % 2 != 0) return false      // odd length can never balance

var openCount = 0                        // (the repo's left-to-right pass)
for (i in 0 until s.length) {
    if (s[i] == '(' || (s[i] == ')' && locked[i] == '0'))
        openCount++                       // can be treated as open
    else openCount--                      // must be close

    if (openCount < 0) return false
}
// + a symmetric right-to-left pass for the closable side
```

<div class="callout keyidea">
<span class="label">Key idea</span>

For an even-length string, a valid assignment exists if and only if no prefix has an unavoidable excess of locked `')'` (verified by sweeping left to right while treating all unlocked slots as `'('`) and no suffix has an unavoidable excess of locked `'('` (verified by sweeping right to left while treating all unlocked slots as `')'`).

</div>

<div class="callout warn">
<span class="label">Warning</span>

Checking only the left-to-right pass is insufficient: on `s = "((("` with `locked = "110"` (even length example: `"(((("`, `locked = "1110"`), the forward pass stays positive everywhere yet the suffix cannot close the locked `'('` characters. Furthermore, checking `s.length % 2 != 0` up front is mandatory because both directional sweeps can stay non-negative on odd-length strings such as `"("` with `locked = "0"`.

</div>

Tracing `s = "))()))"`, `locked = "010100"` across the forward (`openCount`) and backward (`closeCount`) sweeps:

| Pass | Direction | Index `0..5` Effective Roles | Running Counter Trajectory | Result |
|---|---|---|---|---|
| Forward | Left to right | `0:'('`, `1:')'`, `2:'('`, `3:')'`, `4:'('`, `5:'('` | `1, 0, 1, 0, 1, 2` (always `>= 0`) | Pass |
| Backward | Right to left | `5:')'`, `4:')'`, `3:')'`, `2:')'`, `1:')'`, `0:')'` | `1, 2, 3, 4, 5, 6` (always `>= 0`) | Pass (`true`) |

Together with even string length, these two directional invariants generalize the balance counters of [8.17](minimum-add-to-make-parentheses-valid.md) to strings with mutable positions in $O(n)$ time and $O(1)$ space.

## Approach 1: Balance-Range Sweep (Optimal Single Pass)

A single left-to-right scan can maintain the exact interval `[minBalance, maxBalance]` of feasible open-parenthesis counts after each prefix. Locked characters shift both bounds together, while flexible characters decrement `minBalance` and increment `maxBalance`. If `maxBalance` ever becomes negative, even assigning every preceding flexible position to `'('` cannot prevent a prefix deficit, so the algorithm returns `false` immediately.

```kotlin
var minBalance = 0
var maxBalance = 0

for (i in s.indices) {
    if (locked[i] == '1') {
        if (s[i] == '(') { minBalance++; maxBalance++ }
        else { minBalance--; maxBalance-- }
    } else {
        minBalance--       // treat as ')'
        maxBalance++       // treat as '('
    }

    if (maxBalance < 0) return false
    if (minBalance < 0) minBalance = 0     // prefix can't go negative
}
return minBalance == 0
```

**Why `minBalance` is clamped to zero.** Every prefix of a valid parentheses string must maintain a non-negative balance. When `minBalance` drops to `-1`, that branch corresponds to assigning a flexible character to `')'` when the balance was already zero, which produces an invalid prefix. Clamping `minBalance` back to `0` discards only invalid assignments while preserving the exact subset `[0, maxBalance]` of valid reachable balances. At the end of the string, a valid assignment exists if and only if zero lies inside the final feasible interval, which holds precisely when `minBalance == 0` (assuming even length).

## Approach 2: Bidirectional Greedy Sweep (Reference Implementation)

The reference implementation separates the upper-bound check into two symmetric linear passes after rejecting odd-length inputs. The forward pass treats every flexible position as `'('` to confirm that no prefix suffers an unavoidable closing-parenthesis surplus. The backward pass treats every flexible position as `')'` to confirm that no suffix suffers an unavoidable opening-parenthesis surplus. Both passes execute in $O(1)$ auxiliary space.

```kotlin
class CheckifaParenthesesStringCanBeValid {
    /**
     * @param s      parentheses string
     * @param locked '1' fixed, '0' flexible
     * @return       true iff the string can be valid
     */
    fun canBeValid(s: String, locked: String): Boolean {
        if (s.length % 2 != 0) return false

        var openCount = 0
        for (i in 0 until s.length) {
            if (s[i] == '(' || (s[i] == ')' && locked[i] == '0'))
                openCount++
            else openCount--

            if (openCount < 0) return false
        }

        var closeCount = 0
        for (i in s.length - 1 downTo 0) {
            if (s[i] == ')' || (s[i] == '(' && locked[i] == '0'))
                closeCount++
            else closeCount--

            if (closeCount < 0) return false
        }
        return true
    }
}
```

```java
public class CheckIfAParenthesesStringCanBeValid {
    /**
     * @param s      parentheses string
     * @param locked '1' fixed, '0' flexible
     * @return       true iff the string can be valid
     */
    public boolean canBeValid(String s, String locked) {
        if (s.length() % 2 != 0) return false;

        int open = 0;

        for (int i = 0; i < s.length(); i++) {
            if (s.charAt(i) == '(' || (s.charAt(i) == ')' && locked.charAt(i) == '0')) open++;
            else open--;

            if (open < 0) return false;
        }

        int close = 0;

        for (int i = s.length() - 1; i >= 0; i--) {
            if (s.charAt(i) == ')' || (s.charAt(i) == '(' && locked.charAt(i) == '0')) close++;
            else close--;

            if (close < 0) return false;
        }

        return true;
    }
}
```

```cpp
#include <string>

class CheckIfAParenthesesStringCanBeValid {
public:
    /**
     * @param s      parentheses string
     * @param locked '1' fixed, '0' flexible
     * @return       true iff the string can be valid
     */
    bool canBeValid(std::string s, std::string locked) {
        if (s.size() % 2 != 0) return false;

        int open = 0;

        for (int i = 0; i < (int)s.size(); i++) {
            if (s[i] == '(' || (s[i] == ')' && locked[i] == '0')) open++;
            else open--;

            if (open < 0) return false;
        }

        int close = 0;

        for (int i = s.size() - 1; i >= 0; i--) {
            if (s[i] == ')' || (s[i] == '(' && locked[i] == '0')) close++;
            else close--;

            if (close < 0) return false;
        }

        return true;
    }
};
```

```python
def can_be_valid(s: str, locked: str) -> bool:
    """
    @param s:      parentheses string
    @param locked: '1' fixed, '0' flexible
    @return:       true iff the string can be valid
    """
    if len(s) % 2 != 0:
        return False

    open_count = 0

    for i, ch in enumerate(s):
        if ch == "(" or (ch == ")" and locked[i] == "0"):
            open_count += 1
        else:
            open_count -= 1

        if open_count < 0:
            return False

    close_count = 0

    for i in range(len(s) - 1, -1, -1):
        if s[i] == ")" or (s[i] == "(" and locked[i] == "0"):
            close_count += 1
        else:
            close_count -= 1

        if close_count < 0:
            return False

    return True
```

```rust
impl Solution {
    /// @param s      parentheses string
    /// @param locked '1' fixed, '0' flexible
    /// @return       true iff the string can be valid
    pub fn can_be_valid(s: String, locked: String) -> bool {
        let (sb, lb) = (s.as_bytes(), locked.as_bytes());
        if sb.len() % 2 != 0 { return false; }

        let mut open = 0;

        for i in 0..sb.len() {
            if sb[i] == b'(' || (sb[i] == b')' && lb[i] == b'0') { open += 1; }
            else { open -= 1; }

            if open < 0 { return false; }
        }

        let mut close = 0;

        for i in (0..sb.len()).rev() {
            if sb[i] == b')' || (sb[i] == b'(' && lb[i] == b'0') { close += 1; }
            else { close -= 1; }

            if close < 0 { return false; }
        }

        true
    }
}
```

## Dry run

**Input:** `s = "))()))", locked = "010100"`.

```
left pass: i0 ')': locked 0 -> open=1.  i1 ')': locked 1 -> open=0.  i2 '(': open=1.
  i3 ')': locked 0 -> open=2.  i4 ')': locked 1 -> open=1.  i5 ')': locked 0 -> open=2.  OK.
right pass: i5 ')': locked 0 -> close=1.  i4 ')': locked 1 -> close=2.  i3 ')': 0 -> 3.
  i2 '(': locked 1 -> close=2.  i1 ')': 1 -> 3.  i0 ')': 0 -> 4.  OK.
Output: true ✓   (flip the flexible chars: "()(())" works)
```

The two sweeps establish feasibility from both ends of the string: every prefix possesses sufficient open-capable positions to match all locked closing parentheses, and every suffix possesses sufficient close-capable positions to match all locked opening parentheses. Because odd-length strings are rejected before either loop executes, the two non-negativity invariants characterize all validizable inputs.

## Complexity

**Time.** The algorithm inspects each character at most twice across the forward and backward passes:

$$
T(n) = O(n)
$$

**Space.** Only constant-size scalar counters (`openCount` and `closeCount`) are maintained beyond the input strings:

$$
S(n) = O(1)
$$

## Variants & follow-ups

The problem directly extends **Minimum Add To Make Valid** ([8.17](minimum-add-to-make-parentheses-valid.md)), where unmatched parentheses are repaired by insertions rather than by flipping unlocked positions.

A common interview follow-up asks why both directional passes are necessary and why they are jointly sufficient. A prefix with an unrecoverable deficit of opening parentheses or a suffix with an unrecoverable deficit of closing parentheses makes validity impossible, because flexible characters outside the deficient prefix or suffix cannot offset it. Conversely, when the string length is even and both passes stay non-negative, the feasible balance interval `[minBalance, maxBalance]` stays non-empty at every prefix and contains `0` at the end, guaranteeing a consistent assignment of every flexible position.
