# 14.4 Largest Number

> **Source:** [`src/main/kotlin/sorting/LargestNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/sorting/LargestNumber.kt)
> **Pattern:** custom comparator · **Core page**

## The Problem

Given a list of non-negative integers `nums` of length `n`, arrange the elements (using each integer's decimal representation exactly once without splitting its digits) to form the **largest possible number**, and return the result as a decimal string without redundant leading zeros (so an all-zero input returns `"0"` rather than `"00"`). Returning a string is required because the concatenated value can exceed fixed-width 64-bit integer limits.

- Constraints: $1 \le n \le 100$; $0 \le \text{nums}[i] \le 10^9$.

## Examples

```
Input:  nums = [10, 2]
Output: "210"
Explanation: The two possible concatenations are "10" + "2" = "102" and "2" + "10" = "210".
             Because 210 > 102, "2" precedes "10" and the largest formed number is "210".
```

```
Input:  nums = [3, 30, 34, 5, 9]
Output: "9534330"
Explanation: Ordering elements by pairwise concatenation (a before b when a + b > b + a)
             produces ["9", "5", "34", "3", "30"]: "3" precedes "30" because "330" > "303",
             and "34" precedes "3" because "343" > "334". Joining the strings yields "9534330".
```

```
Input:  nums = [0, 0]
Output: "0"
Explanation: Every element is zero. Joining directly would yield "00", which contains a
             leading zero; collapsing all-zero inputs returns the canonical string "0".
```

<figure>
<img src="../figures/ch14_largest_number.svg" alt="Largest Number diagram"/>
</figure>

## Intuition: Pairwise Concatenation Order

Consider arranging `nums = [3, 30, 34, 5, 9]`. Standard numeric sorting fails (`9` must precede `34` even though $9 < 34$), and standard lexicographic string sorting also fails (`"3"` must precede `"30"` because `"330" > "303"`, whereas lexicographically `"30" > "3"`). For an input of $n$ integers, evaluating all $n!$ permutations is intractable at $n = 100$.

Instead, test any two candidates side by side by gluing them in both orders: `"3"` followed by `"30"` yields `"330"` versus `"303"`, so `"3"` belongs ahead of `"30"`, whereas `"34"` followed by `"3"` yields `"343"` versus `"334"`, so `"34"` belongs ahead of `"3"`. The global arrangement problem collapses to this **local pairwise exchange rule**: for any two decimal strings `a` and `b`, `a` must precede `b` if and only if the concatenation `a + b` is lexicographically greater than `b + a`. Because `a + b` and `b + a` have identical character lengths, lexicographic comparison is exact numeric comparison without overflowing 64-bit integers:

```kotlin
strNums.sortWith { a, b -> (b + a).compareTo(a + b) }
```

**Why a single sort is globally optimal (transitivity).** A comparison sort is valid only if the comparator defines a strict weak ordering (in particular, transitivity: if $a \succeq b$ and $b \succeq c$, then $a \succeq c$, where $a \succeq b$ means `a + b >= b + a`). For any positive integer $x$, let $\text{len}(x)$ be its number of decimal digits and let $L(x) = 10^{\text{len}(x)}$ be the base-10 shift multiplier that slides a prefix left by $\text{len}(x)$ places (for example, $L(30) = 10^2 = 100$, so gluing $3$ before $30$ produces $3 \cdot 100 + 30 = 330$). Writing `ab >= ba` numerically for positive integers $a, b$ rearranges cleanly:

$$
a \cdot L(b) + b \ge b \cdot L(a) + a \iff \frac{a}{L(a) - 1} \ge \frac{b}{L(b) - 1}
$$

Each positive integer therefore maps to a single real key $\frac{a}{L(a) - 1}$ (its repeating decimal $0.\overline{a}$), guaranteeing transitivity; zero maps to $0$, placing `"0"` strictly after every positive integer. In the sorting algorithm, this equivalence guarantees that `(b + a).compareTo(a + b)` behaves like sorting by a single scalar key per element, so the sort never encounters an ordering cycle and finishes in one $O(n \log n)$ pass.

<div class="callout keyidea">
<span class="label">Key idea</span>

Sorting strings descending by `(b + a).compareTo(a + b)` orders elements by their repeating-decimal value $\frac{a}{10^{\text{len}(a)} - 1}$. Because this relation is transitive and every adjacent inversion strictly decreases the concatenated value, sorting once yields the globally maximum decimal string.

</div>

For `nums = [3, 30, 34, 5, 9]`, pairwise comparisons resolve prefix ties unambiguously:

| Pair `(a, b)` | `a + b` | `b + a` | Larger Concatenation | Induced Order |
|---------------|---------|---------|----------------------|---------------|
| `("3", "30")` | `"330"` | `"303"` | `"330"` | `"3"` before `"30"` |
| `("3", "34")` | `"334"` | `"343"` | `"343"` | `"34"` before `"3"` |
| `("34", "5")` | `"345"` | `"534"` | `"534"` | `"5"` before `"34"` |
| `("5", "9")` | `"59"` | `"95"` | `"95"` | `"9"` before `"5"` |
| **Final sorted order** | `-` | `-` | `["9", "5", "34", "3", "30"]` | `"9534330"` |

<div class="callout warn">
<span class="label">All-zeros edge case</span>

Because `"0"` sorts after every positive integer, `strNums[0] == "0"` holds if and only if every input element is zero (for example `[0, 0]`). Without an explicit guard returning `"0"`, joining the sorted array produces invalid multi-zero strings such as `"00"`.

</div>

## Approach 1: Exhaustive Permutation Enumeration ($O(n!)$)

Evaluating all $n!$ permutations is intractable for $n = 100$ and motivates reducing the global optimization problem to a transitive pairwise sort.

## Approach 2: Custom-Comparator Sort (Optimal)

```kotlin
class LargestNumber {
    /**
     * @param nums non-negative integers
     * @return     the largest number formed by arranging them, as a string
     */
    fun largestNumber(nums: IntArray): String {
        val strNums = nums.map { it.toString() }.toTypedArray()

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        strNums.sortWith { a, b -> (b + a).compareTo(a + b) }

        // If the largest number is "0", return "0"  (all elements were zero)
        if (strNums[0] == "0") {
            return "0"
        }
        return strNums.joinToString("")
    }
}
```

```java
import java.util.*;

public class LargestNumber {
    /**
     * @param nums non-negative integers
     * @return     the largest number formed by arranging them, as a string
     */
    public String largestNumber(int[] nums) {
        String[] strs = new String[nums.length];

        for (int i = 0; i < nums.length; i++) strs[i] = String.valueOf(nums[i]);

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        Arrays.sort(strs, (a, b) -> (b + a).compareTo(a + b));

        if (strs[0].equals("0")) return "0";     // all elements were zero
        return String.join("", strs);
    }
}
```

```cpp
#include <algorithm>
#include <string>
#include <vector>

class LargestNumber {
public:
    /**
     * @param nums non-negative integers
     * @return     the largest number formed by arranging them, as a string
     */
    std::string largestNumber(std::vector<int>& nums) {
        std::vector<std::string> strs;

        for (int x : nums) strs.push_back(std::to_string(x));

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        std::sort(strs.begin(), strs.end(),
                  [](const std::string& a, const std::string& b) { return a + b > b + a; });

        if (strs[0] == "0") return "0";         // all elements were zero
        std::string result;

        for (auto& s : strs) result += s;
        return result;
    }
};
```

```python
def largest_number(nums: list[int]) -> str:
    """
    @param nums: non-negative integers
    @return:     the largest number formed by arranging them, as a string
    """
    from functools import cmp_to_key

    strs = [str(x) for x in nums]
    # Sort descending by concatenation: "b+a" > "a+b" means b first
    strs.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else 1 if a + b < b + a else 0))

    if strs[0] == "0":
        return "0"                               # all elements were zero

    return "".join(strs)
```

```rust
impl Solution {
    /// @param nums non-negative integers
    /// @return     the largest number formed by arranging them, as a string
    pub fn largest_number(nums: Vec<i32>) -> String {
        let mut strs: Vec<String> = nums.iter().map(ToString::to_string).collect();

        // Sort descending by concatenation: "b+a" > "a+b" means b first
        strs.sort_unstable_by(|a, b| format!("{b}{a}").cmp(&format!("{a}{b}")));

        if strs.first().is_some_and(|s| s == "0") {
            return "0".to_string();
        }

        strs.concat()
    }
}
```

## Dry Run

**Input:** `nums = [3,30,34,5,9]`.

```
as strings: ["3","30","34","5","9"]

sort with comparator (b+a vs a+b):
  compare "3","30": "330" vs "303" -> "330" > "303" -> "3" before "30"
  compare "3","34": "343" vs "334" -> "343" > "334" -> "34" before "3"
  ...full order: ["9","5","34","3","30"]

join: "9" + "5" + "34" + "3" + "30" = "9534330" ✓
```

Comparing `"3"` and `"30"` yields `"330" > "303"`, placing `"3"` ahead of `"30"`. Every adjacent pair in the sorted sequence satisfies the local optimality condition, and transitivity ensures that no non-adjacent swap can increase the concatenated value.

## Complexity

**Time.** Let $n$ be the number of input integers and $L$ be the maximum decimal digit length among them. The comparison sort performs $O(n \log n)$ comparisons, and each comparator invocation compares two concatenated strings of length at most $2L$:

$$
T(n) = O(n \log n) \cdot O(L), \quad L = \text{max digit length}
$$

Each swap decision during sorting pays $O(L)$ character comparisons to evaluate `b + a` against `a + b`.

**Space.** Storing the string representations of all $n$ integers (each up to $L$ characters long):

$$
S(n) = O(n \cdot L)
$$

## Variants and Follow-Ups

- **Custom-Comparator Optimization:** Problems asking for an ordering that maximizes or minimizes a global objective frequently reduce to proving that a local exchange argument defines a transitive comparator.
- **Smallest Number (Dual Problem):** Inverting the comparator to `(a + b).compareTo(b + a)` produces the lexicographically smallest concatenation using the same structure.
- **Correctness Proof via Exchange Argument:** If an optimal arrangement contained adjacent elements $x, y$ with `x + y < y + x`, swapping them would strictly increase the resulting number without affecting any other digits, contradicting optimality. Combined with transitivity, this proves the sorted order is globally optimal.
