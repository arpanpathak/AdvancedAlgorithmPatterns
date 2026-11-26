# 9.34 Reverse Vowels Of A String

> **Source**: [`src/main/kotlin/string/ReverseVowelOfString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/ReverseVowelOfString.kt)
> **Pattern**: two-pointer vowel swap · **Core page**

## The Problem

Given a string `s`, reverse the relative order of all vowels (`a`, `e`, `i`, `o`, `u`, in both lowercase and uppercase) while leaving all other characters in their original positions.

- Constraints: $n \le 3 \times 10^5$.

## Examples

```
Input:  s = "hello"   -> Output: "holle"
Input:  s = "leetcode" -> Output: "leotcede"
```

<figure>
<img src="../figures/ch09_reverse_vowels_of_a_string.svg" alt="Reverse Vowels Of A String diagram"/>
</figure>

## Intuition: Two-Pointer Convergence with Vowel Filtering

### Why a Two-Pass Stack Baseline Is Suboptimal

A straightforward baseline performs two passes over `s`: the first pass pushes every vowel onto an auxiliary stack, and the second pass scans `s` again, replacing each vowel with the top of the stack. Although this runs in $O(n)$ time, it allocates an auxiliary stack of up to $n$ characters and reads the string twice. In languages with mutable character buffers such as C++, this forfeits an $O(1)$ auxiliary-space solution.

### Symmetric Vowel Pairing Invariant

Let $p_0 < p_1 < \dots < p_{k-1}$ denote the sorted indices of all vowels in `s`. Reversing the vowel subsequence exchanges `s[p_j]` with `s[p_{k-1-j}]` for all $0 \le j < \lfloor k / 2 \rfloor$ while leaving every non-vowel index unchanged. This extends the converging two-pointer scan from [Valid Palindrome (9.11)](valid-palindrome.md) by swapping matched vowels instead of comparing characters. Maintaining pointers `start` (from `0`) and `end` (from `s.lastIndex`) enforces the invariant that all vowels outside the closed range `[start, end]` have already been paired and swapped with their symmetric counterparts, and all non-vowels outside `[start, end]` remain untouched. Advancing `start` past a non-vowel or decrementing `end` past a non-vowel narrows the unexamined window without losing any vowel; when both indices point to vowels, swapping them and moving both inward restores the invariant on a strictly smaller range.

<div class="callout keyidea">
<span class="label">Key idea</span>

Two converging pointers locate each symmetric vowel pair $(p_j, p_{k-1-j})$ in a single linear pass, eliminating the auxiliary vowel stack and achieving $O(n)$ time with $O(1)$ extra space on mutable character buffers.

</div>

<div class="callout warn">
<span class="label">Pitfall</span>

Two subtle traps arise in implementation. First, the problem specification includes both lowercase and uppercase vowels (`a, e, i, o, u, A, E, I, O, U`); note that the reference Kotlin snippet below checks lowercase vowels only, whereas the Java, C++, Python, and Rust implementations match both cases. Second, after swapping `result[start]` and `result[end]`, both pointers must move inward (`start++` and `end--`); advancing only one pointer re-swaps the same vowel or causes an infinite loop.

</div>

### Step-by-Step State Progression

Tracing `s = "leetcode"` with `start = 0` and `end = 7`:

| Step | `start` | `s[start]` | `end` | `s[end]` | Branch Taken | Buffer State |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `0` | `'l'` | `7` | `'e'` | `s[start]` non-vowel -> `start++` | `"leetcode"` |
| 2 | `1` | `'e'` | `7` | `'e'` | both vowels -> swap `(1, 7)`, `start++`, `end--` | `"leetcode"` |
| 3 | `2` | `'e'` | `6` | `'d'` | `s[end]` non-vowel -> `end--` | `"leetcode"` |
| 4 | `2` | `'e'` | `5` | `'o'` | both vowels -> swap `(2, 5)`, `start++`, `end--` | `"leotcede"` |
| 5 | `3` | `'t'` | `4` | `'c'` | `s[start]` non-vowel -> `start++` | `"leotcede"` |
| 6 | `4` | `'c'` | `4` | `'c'` | `start < end` is `false` -> terminate | `"leotcede"` |

```kotlin
val vowels = setOf('a', 'e', 'i', 'o', 'u')
val result = StringBuilder(s)
var (start, end) = Pair(0, s.lastIndex)

while (start < end) {
    if (s[start] in vowels && s[end] in vowels) {
        val tmp = result[start]
        result[start] = result[end]
        result[end] = tmp
        start++
        end--
    } else if (s[start] !in vowels) {
        start++
    } else {
        end--
    }
}
return result.toString()
```

## Approach 1: Two-Pointer Swap (Optimal)

```kotlin
class ReverseVowelOfString {
    /**
     * @param s input string
     * @return  vowels reversed
     */
    fun reverseVowels(s: String): String {
        val vowels = setOf('a', 'e', 'i', 'o', 'u')
        val result = StringBuilder(s)

        var (start, end) = Pair(0, s.lastIndex)

        while (start < end) {
            if (s[start] in vowels && s[end] in vowels) {
                val tmp = result[start]
                result[start] = result[end]
                result[end] = tmp
                start++
                end--
            } else if (s[start] !in vowels) {
                start++
            } else {
                end--
            }
        }
        return result.toString()
    }
}
```

```java
public class ReverseVowelsOfAString {
    private boolean isVowel(char c) {
        return "aeiouAEIOU".indexOf(c) != -1;
    }

    /**
     * @param s input string
     * @return  vowels reversed
     */
    public String reverseVowels(String s) {
        char[] chars = s.toCharArray();
        int left = 0, right = chars.length - 1;

        while (left < right) {
            if (isVowel(chars[left]) && isVowel(chars[right])) {
                char tmp = chars[left];
                chars[left] = chars[right];
                chars[right] = tmp;
                left++;
                right--;
            } else if (!isVowel(chars[left])) {
                left++;
            } else {
                right--;
            }
        }
        return new String(chars);
    }
}
```

```cpp
#include <string>

class ReverseVowelsOfAString {
    bool isVowel(char c) {
        c = std::tolower(c);
        return c == 'a' || c == 'e' || c == 'i' || c == 'o' || c == 'u';
    }

public:
    /**
     * @param s input string
     * @return  vowels reversed
     */
    std::string reverseVowels(std::string s) {
        int left = 0, right = s.size() - 1;

        while (left < right) {
            if (isVowel(s[left]) && isVowel(s[right])) {
                std::swap(s[left], s[right]);
                left++;
                right--;
            } else if (!isVowel(s[left])) {
                left++;
            } else {
                right--;
            }
        }
        return s;
    }
};
```

```python
def reverse_vowels(s: str) -> str:
    """
    @param s: input string
    @return:  vowels reversed
    """
    vowels = set("aeiouAEIOU")
    result = list(s)
    left, right = 0, len(s) - 1

    while left < right:
        if result[left] in vowels and result[right] in vowels:
            result[left], result[right] = result[right], result[left]
            left += 1
            right -= 1
        elif result[left] not in vowels:
            left += 1
        else:
            right -= 1

    return "".join(result)
```

```rust
impl Solution {
    /// @param s input string
    /// @return  vowels reversed
    pub fn reverse_vowels(s: String) -> String {
        let mut chars: Vec<char> = s.chars().collect();
        if chars.len() < 2 {
            return s;
        }

        let is_vowel = |c: char| matches!(c, 'a' | 'e' | 'i' | 'o' | 'u' | 'A' | 'E' | 'I' | 'O' | 'U');
        let (mut left, mut right) = (0, chars.len() - 1);

        while left < right {
            if is_vowel(chars[left]) && is_vowel(chars[right]) {
                chars.swap(left, right);
                left += 1;
                right -= 1;
            } else if !is_vowel(chars[left]) {
                left += 1;
            } else {
                right -= 1;
            }
        }
        chars.into_iter().collect()
    }
}
```

## Dry Run

**Input:** `s = "hello"`.

```
h: skip left.  e(1) & o(4): swap -> "holle".  l(2): skip.  l(3): skip.
Output: "holle" ✓
```

## Complexity

**Time.** Each pointer moves monotonically toward the center, visiting each character at most once:

$$
T(n) = O(n)
$$

**Space.** Mutable character storage requires linear auxiliary memory in languages with immutable strings:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Valid Palindrome** ([9.11](valid-palindrome.md)): converging two-pointer scan skipping non-alphanumeric characters.
- **Interview follow-up:** *Why use a three-branch loop?* Swapping only when both pointers reference vowels preserves every non-vowel position, while the two skip branches advance past consonants and punctuation until the next vowel pair is located.
