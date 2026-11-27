# 10.23 Largest Time For Given Digits

> **Source**: [`src/main/kotlin/microsoft/ValidTime.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/microsoft/ValidTime.kt)
> **Pattern**: permutation search with validity filter · **Core page**

## The Problem

Given an array of four decimal digits in the range $[0, 9]$, construct the **largest** valid 24-hour clock time in `HH:MM` format using each digit from the input array exactly once. A valid time requires the hour component `HH` to lie in $[0, 23]$ and the minute component `MM` to lie in $[0, 59]$. If no valid 24-hour time can be formed from the four digits, return the empty string `""`.

## Examples

```
Example 1
Input:  arr = [1, 2, 3, 4]
Output: "23:41"
Explanation:
  Valid 24-hour times formed from {1, 2, 3, 4} include 12:34, 12:43, 13:24,
  14:32, 21:43, 23:14, and 23:41.
  Arrangements starting with 24, 3x, or 4x have hour > 23 and are invalid.
  The chronologically latest valid time is "23:41".

Example 2
Input:  arr = [5, 5, 5, 5]
Output: ""
Explanation:
  Every permutation produces hour 55 > 23, so no valid 24-hour time exists.

Example 3
Input:  arr = [2, 0, 6, 6]
Output: "06:26"
Explanation:
  Choosing hour 20 leaves digits [6, 6] (minute 66 > 59, invalid).
  Testing all 4! = 24 permutations finds the unique valid time "06:26".
```

<figure>
<img src="../figures/ch10_largest_time_for_given_digits.svg" alt="Largest Time For Given Digits diagram"/>
</figure>

## Intuition: Exhaustive Permutation Search with Validity Filtering

Consider `arr = [2, 0, 6, 6]`. A greedy left-to-right choice picks the largest valid hour digits first, forming `20:` and leaving `[6, 6]`, from which no valid minute exists (`66 > 59`), even though the valid time `06:26` exists. Because the input always holds four digits, checking all $4! = 24$ index orderings avoids fragile look-ahead rules completely and guarantees discovering `06:26` on `[2, 0, 6, 6]` and `23:41` on `[1, 2, 3, 4]`.

A greedy left-to-right strategy fails in general because the 24-hour validity constraints couple adjacent slots: committing to `2` in the hour tens place restricts the hour units place to $[0, 3]$ and can consume a small digit required to keep the minute tens place within $[0, 5]$.

Because the complete search space consists of at most $4! = 24 = O(1)$ ordered index arrangements, exhaustive backtracking can test every leaf directly. Letting $\text{HH}$ denote the two-digit hour value formed by the first two positions and $\text{MM}$ denote the two-digit minute value formed by the last two positions, a four-digit candidate is valid if and only if $(0 \le \text{HH} \le 23) \land (0 \le \text{MM} \le 59)$. Moreover, for fixed-width four-character decimal strings `"HHMM"`, lexicographic order is order-isomorphic to chronological time $60 \cdot \text{HH} + \text{MM}$, and every valid four-digit string is strictly greater than the empty sentinel `""`. In the algorithm, this order isomorphism means that at each leaf of depth $4$, parsing `hours` and `minutes` validates the clock bounds and a single string comparison `current > best` retains the latest valid time without converting back to integers.

<div class="callout keyidea">
<span class="label">Key idea</span>

With a constant search space of $4! = 24$ permutations, exhaustive backtracking eliminates positional-coupling heuristics: every index permutation is filtered by $(0 \le \text{HH} \le 23) \land (0 \le \text{MM} \le 59)$, and lexicographic comparison on fixed-width `"HHMM"` strings selects the chronological maximum in $O(1)$ total time.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Usage tracking must index by array position (`used[i]`) rather than by digit value so that repeated digits (such as `[0, 0, 1, 0]` or `[2, 0, 6, 6]`) remain independently selectable. When formatting the final answer as `HH:MM`, the colon separator must be inserted only when `best` is non-empty so that unsatisfiable inputs return `""`.

</div>

Tracing representative leaves on the greedy-breaking input `arr = [2, 0, 6, 6]` illustrates how exhaustive validity filtering discards coupled violations and discovers `"0626"`:

| Leaf `current` | `hours` | `minutes` | Valid (`0..23`, `0..59`) | `current > best` | `best` (after) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `"2066"` | `20` | `66` | `false` (`66 > 59`) | `n/a` | `""` |
| `"2606"` | `26` | `06` | `false` (`26 > 23`) | `n/a` | `""` |
| `"0266"` | `02` | `66` | `false` (`66 > 59`) | `n/a` | `""` |
| `"0626"` | `06` | `26` | `true` | `true` | `"0626"` |
| `"0662"` | `06` | `62` | `false` (`62 > 59`) | `n/a` | `"0626"` |
| `"6026"` | `60` | `26` | `false` (`60 > 23`) | `n/a` | `"0626"` |

Whereas the repository's `ValidTime` variant counts how many permutations satisfy the clock constraints, the optimization variant retains the maximum valid arrangement using the same backtracking permutation engine with a different accumulator:

```kotlin
var best = ""
val seen = BooleanArray(4)

fun backtrack(current: String) {
    if (current.length == 4) {
        val hours = current.substring(0, 2).toInt()
        val minutes = current.substring(2, 4).toInt()
        if (hours in 0..23 && minutes in 0..59 && current > best) best = current
        return
    }
    for (i in digits.indices) {
        if (!seen[i]) { seen[i] = true; backtrack(current + digits[i]); seen[i] = false }
    }
}
```

Comparing candidate times as fixed-width four-character strings (`HHMM`) is mathematically equivalent to numeric comparison. For any two zero-padded decimal strings of identical length, lexicographic character order from most significant digit to least significant digit coincides with chronological order on 24-hour times, and any valid four-digit string is lexicographically greater than the empty sentinel `""`. The algorithm combines the standard permutation backtracking framework from [12.0](../ch12-backtracking/pattern-primer.md) with a constant-time validity predicate at each leaf. (To format the final four-digit string as `HH:MM`, a colon is inserted between index 1 and index 2 when `best` is non-empty.)

## Approach 1: Exhaustive Permutation Generation and Filtering (Optimal)

```kotlin
class LargestTimeForGivenDigits {
    private val digits = intArrayOf(0, 0, 0, 0)
    private val used = BooleanArray(4)
    private var best = ""

    /**
     * @param arr four digits
     * @return    largest valid HH:MM or ""
     */
    fun largestTimeFromDigits(arr: IntArray): String {
        for (i in 0 until 4) digits[i] = arr[i]
        used.fill(false)
        best = ""
        backtrack("")
        return best
    }

    private fun backtrack(current: String) {
        if (current.length == 4) {
            val hours = current.substring(0, 2).toInt()
            val minutes = current.substring(2, 4).toInt()

            if (hours in 0..23 && minutes in 0..59 && current > best) {
                best = current
            }
            return
        }

        for (i in 0 until 4) {
            if (!used[i]) {
                used[i] = true
                backtrack(current + digits[i])
                used[i] = false
            }
        }
    }
}
```

```java
public class LargestTimeForGivenDigits {
    private int[] digits = new int[4];
    private boolean[] used = new boolean[4];
    private String best = "";

    private void backtrack(String cur) {
        if (cur.length() == 4) {
            int h = Integer.parseInt(cur.substring(0, 2));
            int m = Integer.parseInt(cur.substring(2, 4));

            if (h <= 23 && m <= 59 && cur.compareTo(best) > 0) best = cur;
            return;
        }

        for (int i = 0; i < 4; i++) {
            if (!used[i]) {
                used[i] = true;
                backtrack(cur + digits[i]);
                used[i] = false;
            }
        }
    }

    /**
     * @param arr four digits
     * @return    largest valid HH:MM or ""
     */
    public String largestTimeFromDigits(int[] arr) {
        digits = arr.clone();
        used = new boolean[4];
        best = "";
        backtrack("");
        return best;
    }
}
```

```cpp
#include <string>
#include <vector>

class LargestTimeForGivenDigits {
    std::vector<int> digits;
    std::vector<bool> used;
    std::string best;

    void backtrack(std::string cur) {
        if (cur.size() == 4) {
            int h = std::stoi(cur.substr(0, 2));
            int m = std::stoi(cur.substr(2, 2));

            if (h <= 23 && m <= 59 && cur > best) best = cur;
            return;
        }

        for (int i = 0; i < 4; i++) {
            if (!used[i]) {
                used[i] = true;
                backtrack(cur + std::to_string(digits[i]));
                used[i] = false;
            }
        }
    }

public:
    /**
     * @param arr four digits
     * @return    largest valid HH:MM or ""
     */
    std::string largestTimeFromDigits(std::vector<int>& arr) {
        digits = arr;
        used.assign(4, false);
        best = "";
        backtrack("");
        return best;
    }
};
```

```python
def largest_time_from_digits(arr: list[int]) -> str:
    """
    @param arr: four digits
    @return:    largest valid HH:MM or ""
    """
    best = ""
    used = [False] * 4

    def backtrack(cur: str) -> None:
        nonlocal best
        if len(cur) == 4:
            h, m = int(cur[:2]), int(cur[2:])
            if h <= 23 and m <= 59 and cur > best:
                best = cur

            return

        for i in range(4):
            if not used[i]:
                used[i] = True
                backtrack(cur + str(arr[i]))
                used[i] = False

    backtrack("")
    return best
```

```rust
impl Solution {
    /// @param arr four digits
    /// @return    largest valid HH:MM or ""
    pub fn largest_time_from_digits(arr: Vec<i32>) -> String {
        let mut best = String::new();
        let mut used = vec![false; 4];

        fn backtrack(arr: &Vec<i32>, used: &mut Vec<bool>, cur: &mut String, best: &mut String) {
            if cur.len() == 4 {
                let h: i32 = cur[0..2].parse().unwrap();
                let m: i32 = cur[2..4].parse().unwrap();

                if h <= 23 && m <= 59 && cur > best {
                    *best = cur.clone();
                }

                return;
            }

            for i in 0..4 {
                if !used[i] {
                    used[i] = true;
                    let d = arr[i].to_string();
                    cur.push_str(&d);
                    backtrack(arr, used, cur, best);
                    cur.truncate(cur.len() - 1);
                    used[i] = false;
                }
            }
        }

        backtrack(&arr, &mut used, &mut String::new(), &mut best);
        best
    }
}
```

## Dry run

**Input:** `arr = [1,2,3,4]`.

```
permutations: "1234" (12:34 valid, best), "1243" (12:43 valid, better), "1324" (13:24),
"1342" (13:42), "1423" (14:23), "1432" (14:32), "2134" (21:34), "2143" (21:43),
"2314" (23:14), "2341" (23:41 valid — best!), ...  "2413" (24:13 invalid: 24 hours).

Output: "23:41" ✓
```

The validity predicate `h <= 23 && m <= 59` rejects all out-of-range arrangements such as `"2413"`, while lexicographic comparison via `>` retains the chronologically latest valid time among the surviving leaves. When the input is `[5, 5, 5, 5]`, every permutation produces the invalid hour and minute pair `55` and `55`, so the accumulator `best` remains unchanged at `""`.

## Complexity

**Time Complexity.** Backtracking explores at most $4! = 24$ permutations and performs $O(1)$ work at each leaf to parse two-digit substrings and compare fixed-length strings:

$$
T = O(4!) = O(24) = O(1)
$$

**Space Complexity.** The recursion stack reaches a fixed maximum depth of $4$, and the boolean usage array holds $4$ entries:

$$
S = O(4) = O(1)
$$

## Variants & Follow-Ups

**Restore IP Addresses ([12.6](../ch12-backtracking/restore-ip-addresses.md)).** Restoring IP addresses applies the same bounded backtracking and segment-validity filtering structure, checking numeric range bounds ($[0, 255]$) and formatting constraints on fixed-size partitions.

**Why Per-Digit Greedy Selection Fails.** A common interview follow-up asks whether selecting the largest valid digit from left to right suffices. Greedy selection fails because the validity constraints couple adjacent positions: choosing the maximum permissible first hour digit (`2`) restricts the second hour digit to `[0, 3]` and removes a small digit that may be required for the tens place of the minutes (`[0, 5]`). On the input `[2, 0, 6, 6]`, a greedy left-to-right pass commits to `20:` for the hours, leaving `[6, 6]` from which no valid minute value can be formed, and erroneously concludes that no solution exists. In reality, placing `0` first yields the valid time `06:26`. Exhaustive evaluation over all $24$ permutations resolves this positional coupling without ad hoc case analysis.
