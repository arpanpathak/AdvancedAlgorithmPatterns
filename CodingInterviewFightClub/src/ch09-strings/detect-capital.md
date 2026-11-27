# 9.19 Detect Capital

> **Source**: [`src/main/kotlin/string/DetectCapital.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/DetectCapital.kt)
> **Pattern**: capital-count rules · **Core page**

## The Problem

Given a non-empty word consisting of English letters, determine whether its capitalization is valid. Capitalization is valid if and only if one of three cases holds: all letters are uppercase, all letters are lowercase, or only the first letter is uppercase.

- Constraints: $1 \le n \le 100$; `word` contains uppercase and lowercase English letters only.

## Examples

```
Input:  word = "Google"
Output: true
Explanation: Only the first letter 'G' (index 0) is uppercase, while the remaining 5 letters are lowercase.
             This satisfies the title-case rule (1 uppercase letter at index 0).
```

```
Input:  word = "FlaG"
Output: false
Explanation: The word has length 4 and contains 2 uppercase letters ('F' at index 0 and 'G' at index 3).
             It is neither all uppercase (2 != 4), nor all lowercase (2 != 0), nor title case (2 != 1).
```

```
Input:  word = "USA"
Output: true
Explanation: All 3 letters are uppercase (capitals = 3 == word.length), satisfying the all-uppercase rule.
```

<figure>
<img src="../figures/ch09_detect_capital.svg" alt="Detect Capital diagram"/>
</figure>

## Intuition: Single-Pass Capital Count and Three Valid Shapes

Inspecting the four examples reveals a direct counting pattern: `"USA"` has `3` uppercase letters out of `3` total, `"leetcode"` has `0` uppercase letters, `"Google"` has `1` uppercase letter sitting at index `0`, and `"FlaG"` has `2` uppercase letters out of `4`. Counting uppercase letters in one pass and checking whether index `0` is uppercase distinguishes every valid capitalization shape from every invalid one without building any extra strings.

A straightforward baseline instead compares `word` against three transformed copies (`word.uppercase()`, `word.lowercase()`, and title-cased `word`). Although linear in time for a word of length $n = |word|$, that baseline allocates up to three temporary strings of length $n$ and scans `word` multiple times, raising auxiliary space from $O(1)$ to $O(n)$. Conversely, an index-driven state machine that inspects `word[0]` and `word[1]` to select a mode requires explicit guards for single-character inputs ($n = 1$) and extra mode-transition branches.

A scalar counting invariant collapses all three rules into a single allocation-free pass. Let $n = |word|$ be the length of `word`, and let $U = |\{i \in [0, n) : \text{word}[i] \text{ is uppercase}\}|$ denote the total number of uppercase letters in `word`. The valid capitalization patterns correspond to three exact conditions on $U$:

1. All letters uppercase: $U = n$.
2. All letters lowercase: $U = 0$.
3. Title case: $U = 1$ and $\text{word}[0]$ is uppercase.

Every invalid word either has $1 < U < n$ or has $U = 1$ with $\text{word}[0]$ lowercase. Physically, the algorithm scans `word` once to tally $U$ in the integer counter `capitals`, and then returns the three-way disjunction directly in constant time:

```kotlin
var capitals = 0
for (char in word) if (char.isUpperCase()) capitals++

return capitals == word.length ||          // ALL caps
       capitals == 0 ||                    // all lower
       (capitals == 1 && word[0].isUpperCase())   // Title case
```

The third condition requires `word[0].isUpperCase()` because `capitals == 1` alone would also accept invalid words such as `"aBc"`. Requiring the sole uppercase letter to occupy index `0` restricts the rule strictly to title case.

<div class="callout keyidea">
<span class="label">Key idea</span>

The total uppercase count $U$ together with the case of `word[0]` forms a complete invariant for valid capitalization: a word is valid if and only if $U = n$, $U = 0$, or $(U = 1 \land \text{isUpper}(\text{word}[0]))$, yielding $O(n)$ time and $O(1)$ space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Testing `capitals == 1` without checking `word[0].isUpperCase()` falsely accepts words whose single uppercase letter lies after index `0` (such as `"aBc"` or `"leetCode"`). Single-character inputs require no special guard: `"a"` satisfies `capitals == 0` and `"Z"` satisfies `capitals == word.length`.

</div>

The following table traces the count and predicate evaluation across five representative inputs:

| Input `word` | Length $n$ | `capitals` ($U$) | `word[0].isUpperCase()` | `U == n` | `U == 0` | `U == 1 && upper(0)` | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `"USA"` | `3` | `3` | `true` | `true` | `false` | `false` | `true` |
| `"leetcode"` | `8` | `0` | `false` | `false` | `true` | `false` | `true` |
| `"Google"` | `6` | `1` | `true` | `false` | `false` | `true` | `true` |
| `"FlaG"` | `4` | `2` | `true` | `false` | `false` | `false` | `false` |
| `"aBc"` | `3` | `1` | `false` | `false` | `false` | `false` | `false` |

## Implementation Walkthrough

```kotlin
fun detectCapitalUse(word: String): Boolean {
    var capitals = 0
    for (char in word) {
        if (char.isUpperCase()) capitals++
    }
    return capitals == word.length ||
            capitals == 0 ||
            (capitals == 1 && word[0].isUpperCase())
}
```

- **Single-pass tally.** The `for` loop scans `word` left to right and increments `capitals` for each uppercase character. For `"Google"` the tally is 1, for `"FlaG"` it is 2, and for `"USA"` it is 3.
- **Three-way disjunction.** The total count determines validity directly across all three cases:
  - `capitals == word.length`: Every letter is uppercase (`"USA"`).
  - `capitals == 0`: Every letter is lowercase (`"leetcode"`).
  - `capitals == 1 && word[0].isUpperCase()`: Exactly one letter is uppercase and it appears at index `0` (`"Google"`). This rejects `"aBc"` (one uppercase letter, not at index `0`) and `"FlaG"` (two uppercase letters, failing all three predicates).
- **Comparison with state-machine scanning.** Inspecting the first two characters to select an expected case mode and checking the remaining suffix is also $O(n)$, but it introduces branch conditions for single-character inputs and mode transitions. Counting capitals first expresses the specification directly with minimal branching.

For `"FlaG"`, the tally is 2: `2 == 4` is false, `2 == 0` is false, and `2 == 1` is false, returning `false`.

## Approach 1: Count-Then-Test (Reference Implementation, Optimal)

```kotlin
class DetectCapital {
    /**
     * @param word input word
     * @return     true iff capitalization is correct
     */
    fun detectCapitalUse(word: String): Boolean {
        var capitals = 0

        for (char in word) {
            if (char.isUpperCase()) capitals++
        }

        return capitals == word.length ||
                capitals == 0 ||
                (capitals == 1 && word[0].isUpperCase())
    }
}
```

```java
public class DetectCapital {
    /**
     * @param word input word
     * @return     true iff capitalization is correct
     */
    public boolean detectCapitalUse(String word) {
        int caps = 0;

        for (char c : word.toCharArray()) if (Character.isUpperCase(c)) caps++;

        return caps == word.length() || caps == 0 ||
               (caps == 1 && Character.isUpperCase(word.charAt(0)));
    }
}
```

```cpp
#include <string>
#include <cctype>

class DetectCapital {
public:
    /**
     * @param word input word
     * @return     true iff capitalization is correct
     */
    bool detectCapitalUse(std::string word) {
        int caps = 0;

        for (char c : word) if (std::isupper(c)) caps++;

        return caps == (int)word.size() || caps == 0 ||
               (caps == 1 && std::isupper(word[0]));
    }
};
```

```python
def detect_capital_use(word: str) -> bool:
    """
    @param word: input word
    @return:     true iff capitalization is correct
    """
    caps = sum(1 for ch in word if ch.isupper())

    return caps == len(word) or caps == 0 or (caps == 1 and word[0].isupper())
```

```rust
impl Solution {
    /// @param word input word
    /// @return     true iff capitalization is correct
    pub fn detect_capital_use(word: String) -> bool {
        let caps = word.chars().filter(|c| c.is_uppercase()).count();

        caps == word.len()
            || caps == 0
            || (caps == 1 && word.chars().next().is_some_and(char::is_uppercase))
    }
}
```

## Dry Run

**Input:** `word = "FlaG"` (length `4`).

```
idx | char | isUpperCase | capitals
----+------+-------------+---------
  0 | 'F'  | true        | 1
  1 | 'l'  | false       | 1
  2 | 'a'  | false       | 1
  3 | 'G'  | true        | 2

Check predicates with capitals = 2, length = 4, word[0].isUpperCase() = true:
  capitals == 4 -> false
  capitals == 0 -> false
  capitals == 1 && true -> false
Output: false ✓
```

## Complexity

Let $n = |word|$ be the length of the input word.

**Time.** The loop inspects each character of `word` once to compute `capitals`, followed by a constant-time boolean check:

$$
T(n) = O(n)
$$

**Space.** Only a single integer counter `capitals` is maintained:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Interview follow-up:** "Why are the three count conditions both necessary and sufficient?" The problem permits all uppercase (`caps == n`), all lowercase (`caps == 0`), or title case (`caps == 1` with index 0 uppercase). Any mixed-case string with uppercase letters after index 0 either has `1 < caps < n` or has `caps == 1` with a lowercase first character, so the three-way disjunction partitions valid and invalid inputs exactly.
