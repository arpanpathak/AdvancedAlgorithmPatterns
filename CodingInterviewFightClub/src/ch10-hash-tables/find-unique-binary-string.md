# 10.28 Find Unique Binary String

> **Source**: [`src/main/kotlin/string/FindUniqueBinaryString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/FindUniqueBinaryString.kt)
> **Pattern**: Cantor diagonal · **Core page**

## The Problem

Given an array `nums` containing $n$ distinct binary strings, each of length $n$, return any binary string of length $n$ that does not appear in `nums`. If multiple valid strings exist, any one of them is acceptable.

- Constraints: $1 \le n \le 16$; every string in `nums` has length $n$ and consists exclusively of `'0'` and `'1'`.

## Examples

```
Example 1
Input:  nums = ["01", "10"]
Output: "11"
Explanation:
  The 2-bit strings are "00", "01", "10", and "11".
  Flipping the diagonal bits nums[0][0] = '0' -> '1' and nums[1][1] = '0' -> '1'
  produces "11", which is absent from nums ("00" is also a valid output).

Example 2
Input:  nums = ["00", "01"]
Output: "10"
Explanation:
  Flipping the diagonal bits nums[0][0] = '0' -> '1' and nums[1][1] = '1' -> '0'
  produces "10", which differs from "00" at index 0 and from "01" at index 1
  ("11" is also a valid output).

Example 3
Input:  nums = ["111", "011", "001"]
Output: "000"
Explanation:
  The diagonal bits are nums[0][0] = '1', nums[1][1] = '1', and nums[2][2] = '1'.
  Inverting each yields "000", which cannot match any of the 3 input strings.
```

<figure>
<img src="../figures/ch10_find_unique_binary_string.svg" alt="Find Unique Binary String diagram"/>
</figure>

## Intuition: Cantor Diagonalization

Consider `nums = ["111", "011", "001"]`. Stack the three strings as rows of a `3 x 3` grid and read down the main diagonal: row `0` has `'1'` at position `0`, row `1` has `'1'` at position `1`, and row `2` has `'1'` at position `2`. Flipping every diagonal bit produces `"000"`, which disagrees with `"111"` at index `0`, with `"011"` at index `1`, and with `"001"` at index `2`, guaranteeing that `"000"` cannot match any input string.

A search-based baseline inserts all $n$ input strings into a hash set and enumerates candidate binary strings of length $n$ until an absent string is located. Even when integer iteration stops after at most $n + 1$ probes, hashing or parsing all $n$ strings of length $n$ still incurs $\Omega(n^2)$ time and $\Omega(n^2)$ auxiliary space, while unpruned backtracking explores up to $O(2^n)$ branches. Both strategies pay to inspect all $n^2$ input characters even though excluding $n$ strings requires distinguishing each string at only a single coordinate.

Although there are $2^n$ binary strings of length $n$, only $n$ of them appear in `nums`. View `nums` as an $n \times n$ binary matrix $A$ whose entry $A_{i,j} = \text{nums}[i][j]$ is the $j$-th bit of the $i$-th string. Cantor's diagonalization argument constructs a guaranteed-missing string directly in linear time by inverting each diagonal entry $A_{i,i}$, setting `result[i] = flip(nums[i][i])` for every index $0 \le i < n$. In the algorithm, a single loop over `i` from `0` to `n - 1` reads only the $n$ diagonal characters and appends their flipped bits to a `StringBuilder`:

<div class="callout keyidea">
<span class="label">Key idea</span>

Defining $\text{result}[i] = \neg \text{nums}[i][i]$ for $0 \le i < n$ enforces the diagonal separation invariant: for every index $k \in [0, n)$, $\text{result}[k] \neq \text{nums}[k][k]$, so `result` cannot equal `nums[k]`. Constructing a witness directly from the $n$ diagonal entries avoids hash tables and candidate search, achieving $O(n)$ time while reading only $n$ of the $n^2$ input characters.

</div>

<div class="callout warn">
<span class="label">Dimension precondition</span>

Cantor diagonalization depends strictly on the square input guarantee: there are exactly $n$ strings, each of length $n$. If an input contained $m > n$ strings of length $n$, flipping $n$ diagonal positions would guarantee separation from only the first $n$ strings, leaving the remaining $m - n$ strings unconstrained and requiring hash-set or trie-based search instead.

</div>

```kotlin
val n = nums.size
val sb = StringBuilder()

for (i in 0 until n) {
    sb.append(if (nums[i][i] == '0') '1' else '0')
}
return sb.toString()
```

The uniqueness guarantee follows by contradiction. Suppose the constructed string `result` were equal to `nums[k]` for some index $0 \le k < n$. Comparing both strings at character index $k$ yields `result[k] = flip(nums[k][k]) != nums[k][k]`, which contradicts their assumed equality. Because `result` differs from every string in `nums` in at least one index, it cannot belong to `nums`. This eliminates the need for hash-set membership tests or backtracking enumeration (compare [12.x](../ch12-backtracking/pattern-primer.md)).

The table below traces the diagonal construction on `nums = ["111", "011", "001"]`:

| Step `i` | `nums[i]` | Diagonal bit `nums[i][i]` | Complement bit | `result` prefix | Input strings separated |
|---|---|---|---|---|---|
| `0` | `"111"` | `'1'` | `'0'` | `"0"` | `{"111"}` |
| `1` | `"011"` | `'1'` | `'0'` | `"00"` | `{"111", "011"}` |
| `2` | `"001"` | `'1'` | `'0'` | `"000"` | `{"111", "011", "001"}` |

## Approach 1: Hash-Set Membership with Backtracking

One baseline inserts all $n$ input strings (or their integer encodings) into a hash set and enumerates candidate binary strings of length $n$ via backtracking or integer iteration until a candidate absent from the set is encountered. Because at most $n$ candidates can be rejected before an absent string is found, scanning integers from $0$ to $n$ takes $O(n^2)$ time to convert and hash strings, while unpruned backtracking explores up to $O(2^n)$ states. Both variants require auxiliary hash-table storage and unnecessary work compared to direct construction.

## Approach 2: Cantor Diagonal Construction (Optimal)

```kotlin
class FindUniqueBinaryString {
    /**
     * @param nums n binary strings of length n
     * @return     a binary string not in nums
     */
    fun findDifferentBinaryString(nums: Array<String>): String {
        val n = nums.size
        val sb = StringBuilder()

        for (i in 0 until n) {
            sb.append(if (nums[i][i] == '0') '1' else '0')
        }
        return sb.toString()
    }
}
```

```java
public class FindUniqueBinaryString {
    /**
     * @param nums n binary strings of length n
     * @return     a binary string not in nums
     */
    public String findDifferentBinaryString(String[] nums) {
        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < nums.length; i++) {
            sb.append(nums[i].charAt(i) == '0' ? '1' : '0');
        }

        return sb.toString();
    }
}
```

```cpp
#include <string>
#include <vector>

class FindUniqueBinaryString {
public:
    /**
     * @param nums n binary strings of length n
     * @return     a binary string not in nums
     */
    std::string findDifferentBinaryString(std::vector<std::string>& nums) {
        std::string result;

        for (int i = 0; i < (int)nums.size(); i++) {
            result += nums[i][i] == '0' ? '1' : '0';
        }

        return result;
    }
};
```

```python
def find_different_binary_string(nums: list[str]) -> str:
    """
    @param nums: n binary strings of length n
    @return:     a binary string not in nums
    """
    return "".join("1" if nums[i][i] == "0" else "0" for i in range(len(nums)))
```

```rust
impl Solution {
    /// @param nums n binary strings of length n
    /// @return     a binary string not in nums
    pub fn find_different_binary_string(nums: Vec<String>) -> String {
        nums.iter()
            .enumerate()
            .map(|(i, s)| if s.as_bytes()[i] == b'0' { '1' } else { '0' })
            .collect()
    }
}
```

## Reading the Code: Detailed Walkthrough

```kotlin
val n = nums.size
val sb = StringBuilder()
for (i in 0 until n) {
    sb.append(if (nums[i][i] == '0') '1' else '0')
}
return sb.toString()
```

This implementation translates **Cantor's diagonal argument** from set theory directly into an $O(n)$ algorithm. Viewing the $n$ input strings of length $n$ as the rows of an $n \times n$ binary matrix, the loop traverses the main diagonal from `(0, 0)` to `(n - 1, n - 1)` and complements every bit encountered.

The expression `nums[i][i]` samples exactly one character from each input string at a distinct column index: row `i`, column `i`. Complementing that character (`'0'` to `'1'` and `'1'` to `'0'`) establishes a formal invariant: the output string disagrees with `nums[0]` at position 0, with `nums[1]` at position 1, and in general with `nums[k]` at position `k` for every $0 \le k < n$. A string that disagrees with every member of a set at a designated coordinate cannot equal any element of that set.

The efficiency of the method stems from constructive existence rather than search. Because $2^n > n$ for all $n \ge 1$, the vast majority of length-$n$ binary strings are valid answers; diagonalization constructs a valid witness deterministically in $O(n)$ time without allocating a hash set or enumerating candidates. Tracing `nums = ["01", "10"]`, iteration `i = 0` reads `nums[0][0] = '0'` and appends `'1'`, and iteration `i = 1` reads `nums[1][1] = '0'` and appends `'1'`, producing `"11"`, which is absent from the input.

## Dry Run

**Input:** `nums = ["01","10"]`.

```
i=0: nums[0][0]='0' -> '1'.  i=1: nums[1][1]='0' -> '1'.
Output: "11" ✓  (not in {"01","10"})
```

## Complexity

**Time.** The loop executes $n$ constant-time character inspections and buffer appends:

$$
T(n) = O(n)
$$

**Space.** Aside from the output string buffer of length $n$, the algorithm uses $O(1)$ auxiliary memory:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

**Mathematical justification (interview follow-up).** An interviewer may ask why the diagonal construction is unconditionally valid. The pigeonhole principle guarantees only that an absent string exists, since $n$ strings cannot cover all $2^n$ binary sequences of length $n$. Cantor's diagonal argument strengthens this existential fact into an explicit $O(n)$ construction by forcing the output to contradict each input string `nums[i]` at coordinate `i`, thereby certifying exclusion from the entire input set without inspecting the remaining $n^2 - n$ off-diagonal characters.
