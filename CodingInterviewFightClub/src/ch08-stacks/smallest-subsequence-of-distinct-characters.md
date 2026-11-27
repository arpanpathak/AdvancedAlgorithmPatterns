# Smallest Subsequence of Distinct Characters

> **Source:** [`src/main/kotlin/stack/SmallestSubsequenceOfDistinctCharacters.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/stack/SmallestSubsequenceOfDistinctCharacters.kt)
> **Pattern:** greedy monotonic stack with last-occurrence lookahead · **Core page**

## The Problem

Given a string `s` consisting of lowercase English letters, return the **lexicographically smallest subsequence** of `s` that contains every distinct character of `s` exactly once.

A subsequence is obtained by deleting zero or more characters without changing the relative order of the remaining characters.

- Constraints: $1 \le \text{s.length} \le 1000$; `s[i]` is in `'a'..'z'`.

## Examples

```
Input:  s = "bcabc"
Output: "abc"
Explanation: Distinct characters are {a, b, c}; "abc" appears at indices (2, 3, 4).

Input:  s = "cbacdcbc"
Output: "acdb"
Explanation: Distinct characters are {a, b, c, d}; "acdb" is the smallest valid subsequence.
```

<figure>
<img src="../figures/ch08_smallest_subsequence_of_distinct_characters.svg" alt="Smallest Subsequence of Distinct Characters diagram"/>
</figure>

## Intuition: Deferring Larger Characters That Still Appear Later

Consider `s = "bcabc"`, where the last index of each letter is `last['a'] = 2`, `last['b'] = 3`, `last['c'] = 4`.
- At `i = 0 ('b')`, push `'b'` -> stack `['b']`.
- At `i = 1 ('c')`, `'c' > 'b'`, so push `'c'` -> stack `['b', 'c']`.
- At `i = 2 ('a')`, `'a'` is smaller than `'c'` AND `last['c'] = 4 > 2`, meaning `'c'` appears again later, so popping `'c'` is safe. Next, `'a'` is smaller than `'b'` AND `last['b'] = 3 > 2`, so popping `'b'` is also safe. Push `'a'` -> stack `['a']`.
- At `i = 3 ('b')` and `i = 4 ('c')`, push both -> stack `['a', 'b', 'c']`, yielding `"abc"`.

In contrast, if a larger character on top of the stack has `lastIndex[top] < i`, it has no remaining occurrences to the right; popping it would omit that character permanently, so it must stay locked in place.

### Why Baseline Approaches Fail

Generating all subsequences containing each distinct character once requires choosing one occurrence index per distinct character. If a string of length $n$ contains $k \le 26$ distinct characters each appearing $n/k$ times, the product of occurrence counts can reach $(n/k)^k$, which is exponential in $k$ and infeasible even for $n = 100$.

### Structural Invariant

Precompute `lastIndex[ch]` as the largest index $j$ where `s[j] == ch`. Maintain a stack $S$ representing a candidate prefix of the answer and a boolean table `inStack[0..25]` recording membership in $S$. At step $i$ with character $c = s[i]$:

1. **Duplicate Skip:** If `inStack[c]` is `true`, skip $c$. Because $c$ was already placed earlier in a position where every character following it either is larger than $c$ or could not be moved earlier, replacing the earlier copy of $c$ with the later copy at $i$ cannot produce a lexicographically smaller string.
2. **Greedy Exchange:** While $S$ is non-empty, `S.top() > c`, and `lastIndex[S.top()] > i`, pop `S.top()` and clear its `inStack` flag. Moving `S.top()` to a later occurrence strictly decreases the string at the popped position while preserving feasibility because another copy of `S.top()` exists at index `lastIndex[S.top()] > i`.
3. **Commit:** Push $c$ onto $S$ and set `inStack[c] = true`.

By induction over $i$, after processing index $n - 1$, $S$ contains every distinct character of $s$ exactly once and no valid subsequence can be lexicographically smaller at its first differing index.

<div class="callout keyidea">
<span class="label">Key idea</span>

A greedy monotonic increasing stack is optimal because lexicographical order prioritizes the leftmost position. A larger character at the top of the stack should be evicted in favor of a smaller incoming character if and only if at least one copy of the evicted character remains to the right (`lastIndex[top] > i`).

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Always check `if (inStack[c - 'a']) continue` *before* running the `while` pop loop. If an incoming character `c` is already on the stack and the loop ran anyway, it could pop smaller-or-larger characters between the earlier `c` and the current index, corrupting the subsequence. Note also that the original Kotlin source file includes an unused `import oracle.net.aso.b.i` line from an IDE auto-import; remove that import when compiling standalone.

</div>

### Intermediate State Progression

Tracing `s = "cbacdcbc"` (`last`: `a:2, b:6, c:7, d:4`):

| `i` | `c = s[i]` | `inStack[c]`? | Popped (`top > c` and `last[top] > i`) | Stack After Step |
|---|---|---|---|---|
| `0` | `'c'` | No | None | `['c']` |
| `1` | `'b'` | No | `'c'` (`last['c']=7 > 1`) | `['b']` |
| `2` | `'a'` | No | `'b'` (`last['b']=6 > 2`) | `['a']` |
| `3` | `'c'` | No | None | `['a', 'c']` |
| `4` | `'d'` | No | None | `['a', 'c', 'd']` |
| `5` | `'c'` | Yes | Skipped | `['a', 'c', 'd']` |
| `6` | `'b'` | No | None (`last['d']=4 < 6`, stops) | `['a', 'c', 'd', 'b']` |
| `7` | `'c'` | Yes | Skipped | `['a', 'c', 'd', 'b']` |

## Approach 1: Recursive Choice Over Character Occurrences ($O((n/k)^k)$)

Collect the list of indices for each distinct character, choose one index per character, sort the chosen indices, and keep the lexicographically smallest resulting string. Even with branch-and-bound pruning, the search space grows exponentially in the alphabet size $k$.

## Approach 2: Greedy Monotonic Stack with Last-Index Table (Reference Implementation, Optimal)

```kotlin
import oracle.net.aso.b.i

class SmallestSubsequenceOfDistinctCharacters {
    fun smallestSubsequence(s: String): String {
        val lastIndex = IntArray(26) {-1}
        val inStack = BooleanArray(26)
        val stack = ArrayDeque<Char>()

        for (i in s.indices)
            lastIndex[s[i] - 'a'] = i

        for (i in s.indices) {
            val c = s[i]

            if (inStack[c - 'a']) continue

            while (stack.isNotEmpty() && stack.last() > c && lastIndex[stack.last() - 'a'] > i)  {
                inStack[stack.removeLast() - 'a'] = false
            }

            stack.addLast(c)
            inStack[c - 'a'] = true
        }

        return stack.joinToString("")
    }
}
```

```java
public class SmallestSubsequenceOfDistinctCharacters {
    public String smallestSubsequence(String s) {
        int[] lastIndex = new int[26];

        for (int i = 0; i < s.length(); i++) {
            lastIndex[s.charAt(i) - 'a'] = i;
        }

        boolean[] inStack = new boolean[26];
        StringBuilder stack = new StringBuilder();

        for (int i = 0; i < s.length(); i++) {
            char c = s.charAt(i);
            int idx = c - 'a';
            if (inStack[idx]) {
                continue;
            }

            while (stack.length() > 0) {
                char top = stack.charAt(stack.length() - 1);
                if (top > c && lastIndex[top - 'a'] > i) {
                    inStack[top - 'a'] = false;
                    stack.deleteCharAt(stack.length() - 1);
                } else {
                    break;
                }
            }

            stack.append(c);
            inStack[idx] = true;
        }

        return stack.toString();
    }
}
```

```cpp
#include <array>
#include <string>

class SmallestSubsequenceOfDistinctCharacters {
public:
    std::string smallestSubsequence(const std::string& s) {
        std::array<int, 26> lastIndex{};
        lastIndex.fill(-1);

        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            lastIndex[s[i] - 'a'] = i;
        }

        std::array<bool, 26> inStack{};
        std::string stack;

        for (int i = 0; i < static_cast<int>(s.size()); ++i) {
            char c = s[i];
            int idx = c - 'a';
            if (inStack[idx]) {
                continue;
            }

            while (!stack.empty() && stack.back() > c && lastIndex[stack.back() - 'a'] > i) {
                inStack[stack.back() - 'a'] = false;
                stack.pop_back();
            }

            stack.push_back(c);
            inStack[idx] = true;
        }

        return stack;
    }
};
```

```python
def smallest_subsequence(s: str) -> str:
    last_index = {ch: i for i, ch in enumerate(s)}
    in_stack: set[str] = set()
    stack: list[str] = []

    for i, c in enumerate(s):
        if c in in_stack:
            continue

        while stack and stack[-1] > c and last_index[stack[-1]] > i:
            in_stack.remove(stack.pop())

        stack.append(c)
        in_stack.add(c)

    return "".join(stack)
```

```rust
impl Solution {
    pub fn smallest_subsequence(s: String) -> String {
        let bytes = s.as_bytes();
        let mut last_index = [0usize; 26];

        for (i, &b) in bytes.iter().enumerate() {
            last_index[(b - b'a') as usize] = i;
        }

        let mut in_stack = [false; 26];
        let mut stack: Vec<u8> = Vec::with_capacity(26);

        for (i, &b) in bytes.iter().enumerate() {
            let idx = (b - b'a') as usize;
            if in_stack[idx] {
                continue;
            }

            while stack
                .last()
                .is_some_and(|&top| top > b && last_index[(top - b'a') as usize] > i)
            {
                if let Some(popped) = stack.pop() {
                    in_stack[(popped - b'a') as usize] = false;
                }
            }

            stack.push(b);
            in_stack[idx] = true;
        }

        String::from_utf8(stack).unwrap_or_default()
    }
}
```

## Dry Run

**Input:** `s = "cbacdcbc"`.

```
lastIndex: a=2, b=6, c=7, d=4
i=0 'c': push 'c'                                  -> stack="c"
i=1 'b': 'c'>'b' & last['c']=7>1 -> pop 'c'; push  -> stack="b"
i=2 'a': 'b'>'a' & last['b']=6>2 -> pop 'b'; push  -> stack="a"
i=3 'c': 'a'<'c' -> push 'c'                       -> stack="ac"
i=4 'd': 'c'<'d' -> push 'd'                       -> stack="acd"
i=5 'c': inStack['c'] == true -> skip              -> stack="acd"
i=6 'b': 'd'>'b' but last['d']=4<6 -> stop; push   -> stack="acdb"
i=7 'c': inStack['c'] == true -> skip              -> stack="acdb"
return "acdb"
```

## Complexity

**Time.** Let $n$ be the length of `s`. Computing `lastIndex` takes $O(n)$ time. In the main loop, each character position in `s` is pushed onto the stack at most once and popped at most once:

$$
T(n) = O(n)
$$

**Space.** For a fixed alphabet of size $|\Sigma| = 26$, `lastIndex`, `inStack`, and `stack` each hold at most $26$ entries:

$$
S(n) = O(|\Sigma|) = O(1)
$$

## Variants and Follow-Ups

- **Remove Duplicate Letters** ([remove-duplicate-letters.md](remove-duplicate-letters.md)): identical problem specification with the same greedy monotonic stack solution.
- **Remove K Digits** ([remove-k-digits.md](remove-k-digits.md)): uses a monotonic increasing stack to minimize a lexicographical string subject to a fixed budget of $k$ deletions rather than last-occurrence constraints.
- **Largest Subsequence of Distinct Characters:** Flip the comparison from `stack.last() > c` to `stack.last() < c` to obtain the lexicographically largest subsequence containing each distinct character once.
