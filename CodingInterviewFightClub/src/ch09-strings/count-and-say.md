# 9.12 Count And Say

> **Source:** [`src/main/kotlin/string/CountAndSay.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/CountAndSay.kt)
> **Pattern:** run-length iteration · **Core page**

## The Problem

The count-and-say sequence is defined recursively with base case `countAndSay(1) = "1"`. Each subsequent term is the run-length encoding of the preceding term: `"1"` is read as one `1` (`"11"`), `"11"` as two `1`s (`"21"`), and so on. Given a positive integer `n`, return the $n$-th term.

- Constraints: $1 \le n \le 30$; intermediate and final strings grow exponentially in length with $n$.

## Examples

```
Input:  n = 4
Output: "1211"
Explanation: Starting from the base case:
             - n = 1: "1"
             - n = 2: "1" has one '1' -> "11"
             - n = 3: "11" has two '1's -> "21"
             - n = 4: "21" has one '2' followed by one '1' -> "1211"
```

```
Input:  n = 5
Output: "111221"
Explanation: Term 4 is "1211". Splitting "1211" into maximal contiguous runs gives:
             - "1"  -> one '1'  -> "11"
             - "2"  -> one '2'  -> "12"
             - "11" -> two '1's -> "21"
             Concatenating these run-length encodings produces "111221".
```

<figure>
<img src="../figures/ch09_count_and_say.svg" alt="Count And Say diagram"/>
</figure>

## Intuition: Iterative Run-Length Encoding

Starting from term 1 (`"1"`), each term is built by reading the previous term aloud as consecutive streaks of identical digits. For example, term 4 is `"1211"`: scanning left to right finds one `'1'`, then one `'2'`, then two `'1'`s. Writing each streak's count immediately before its digit produces `"11"` + `"12"` + `"21"` = `"111221"`, which is term 5.

Two common implementation pitfalls degrade runtime or memory usage. Let $S_k$ denote the $k$-th term of the sequence. First, constructing $S_{k+1}$ through repeated immutable string concatenation (`next = next + count + ch`) copies the entire accumulated prefix on every run emission, turning a linear $O(|S_k|)$ scan into $\Theta(|S_k|^2)$ time per pass; because $|S_{30}| = 4{,}462$, quadratic copying performs millions of redundant character transfers. Second, implementing the recurrence recursively holds $n$ call-stack frames and up to $n$ intermediate strings live simultaneously, even though term $S_{k+1}$ depends solely on its immediate predecessor $S_k$.

The structural invariant is that every term $S_k$ decomposes uniquely into $m$ maximal contiguous runs of identical digits, where the $j$-th run consists of $c_j$ consecutive copies of digit $d_j$ and adjacent runs carry distinct digits ($d_j \neq d_{j+1}$):

$$
S_k = d_1^{c_1} d_2^{c_2} \cdots d_m^{c_m}, \qquad d_j \neq d_{j+1}
$$

In the algorithm, a single left-to-right scan over `result` increments `count` while `result[i] == result[i - 1]` to measure $c_j$; whenever the character changes, it appends the pair $\langle c_j, d_j \rangle$ (`count` followed by `result[i - 1]`) to a mutable buffer and resets `count = 1`. Because $S_1 = \text{"1"}$ contains no digit larger than `'3'` and no run ever exceeds length 3 for $k \ge 1$ (a property established by Conway's cosmological theorem, with asymptotic length growth factor $\lambda \approx 1.303577$ per step), each pass costs $O(|S_k|)$ time and the geometric sum of all intermediate lengths remains $O(|S_n|)$. Repeating this transformation $n - 1$ times starting from `"1"` yields the $n$-th term:

```kotlin
var result = "1"
repeat(n - 1) {
    result = buildString {
        var count = 1
        for (i in 1 until result.length) {
            if (result[i] == result[i - 1]) count++
            else { append(count).append(result[i - 1]); count = 1 }
        }
        append(count).append(result.last())    // flush the final run
    }
}
return result
```

**Why `repeat(n - 1)`?** Because term 1 (`"1"`) is the initial state, $n - 1$ run-length encoding passes advance the state to term $n$.

**Why flush `result.last()` after the loop?** The `else` branch emits a run only when a character differs from its predecessor. The final run reaches the end of the string without triggering a transition, so an explicit post-loop flush is required to emit its count and digit.

<div class="callout keyidea">
<span class="label">Key idea</span>

Partitioning $S_k$ into maximal equal-digit runs in one left-to-right scan into a mutable string buffer computes $S_{k+1}$ in $O(|S_k|)$ time. Iterating $n - 1$ times retains only the current and next terms in memory, bounding total work by $O(|S_n|)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Because the loop emits a run only on a boundary where `result[i] != result[i - 1]`, omitting the post-loop flush `append(count).append(result.last())` drops the trailing run on every pass. On the base term `"1"`, the loop range `1 until 1` is empty, so the post-loop flush is the only statement that emits `"11"`.

</div>

The following table traces the term-by-term progression for `n = 5`:

| Pass | Term index $k$ | Input `result` | Maximal runs `(digit, count)` | Emitted next term |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `1 -> 2` | `"1"` | `('1', 1)` | `"11"` |
| 2 | `2 -> 3` | `"11"` | `('1', 2)` | `"21"` |
| 3 | `3 -> 4` | `"21"` | `('2', 1)`, `('1', 1)` | `"1211"` |
| 4 | `4 -> 5` | `"1211"` | `('1', 1)`, `('2', 1)`, `('1', 2)` | `"111221"` |

## Approach 1: Recursive Sequence Generation

A recursive implementation defines `countAndSay(n)` by encoding the result of `countAndSay(n - 1)`. Because the recurrence is strictly linear (each term depends solely on its immediate predecessor), recursion adds $O(n)$ call-stack frames with no algorithmic benefit over iteration.

## Approach 2: Iterative Run-Length Encoding (Reference Implementation, Optimal)

```kotlin
class CountAndSay {
    /**
     * @param n term index (1-based)
     * @return  the n-th count-and-say term
     */
    fun countAndSay(n: Int): String {
        var result = "1"

        repeat(n - 1) {
            val nextSequence = buildString {
                var count = 1
                for (i in 1 until result.length) {
                    if (result[i] == result[i - 1]) {
                        count++
                    } else {
                        append(count).append(result[i - 1])
                        count = 1
                    }
                }
                append(count).append(result.last())    // flush the final run
            }
            result = nextSequence
        }
        return result
    }
}
```

```java
public class CountAndSay {
    /**
     * @param n term index (1-based)
     * @return  the n-th count-and-say term
     */
    public String countAndSay(int n) {
        String result = "1";

        for (int step = 1; step < n; step++) {
            StringBuilder next = new StringBuilder();
            int count = 1;

            for (int i = 1; i < result.length(); i++) {
                if (result.charAt(i) == result.charAt(i - 1)) count++;
                else {
                    next.append(count).append(result.charAt(i - 1));
                    count = 1;
                }
            }
            next.append(count).append(result.charAt(result.length() - 1));   // flush
            result = next.toString();
        }

        return result;
    }
}
```

```cpp
#include <string>

class CountAndSay {
public:
    /**
     * @param n term index (1-based)
     * @return  the n-th count-and-say term
     */
    std::string countAndSay(int n) {
        std::string result = "1";

        for (int step = 1; step < n; step++) {
            std::string next;
            int count = 1;

            for (int i = 1; i < (int)result.size(); i++) {
                if (result[i] == result[i - 1]) count++;
                else {
                    next += std::to_string(count) + result[i - 1];
                    count = 1;
                }
            }
            next += std::to_string(count) + result.back();   // flush the final run
            result = next;
        }

        return result;
    }
};
```

```python
def count_and_say(n: int) -> str:
    """
    @param n: term index (1-based)
    @return:  the n-th count-and-say term
    """
    result = "1"

    for _ in range(n - 1):
        next_seq = []
        count = 1

        for i in range(1, len(result)):
            if result[i] == result[i - 1]:
                count += 1
            else:
                next_seq.append(str(count) + result[i - 1])
                count = 1
        next_seq.append(str(count) + result[-1])    # flush the final run
        result = "".join(next_seq)

    return result
```

```rust
impl Solution {
    /// @param n term index (1-based)
    /// @return  the n-th count-and-say term
    pub fn count_and_say(n: i32) -> String {
        let mut result = String::from("1");

        for _ in 1..n {
            let bytes = result.as_bytes();
            let mut next = String::new();
            let mut count = 1usize;

            for i in 1..bytes.len() {
                if bytes[i] == bytes[i - 1] {
                    count += 1;
                } else {
                    next.push_str(&count.to_string());
                    next.push(bytes[i - 1] as char);
                    count = 1;
                }
            }
            if let Some(&last) = bytes.last() {
                next.push_str(&count.to_string());
                next.push(last as char);
            }
            result = next;
        }

        result
    }
}
```

## Dry Run

**Input:** `n = 4`.

```
result = "1"
step 1: scan "1": final run count=1, digit '1' -> "11"
step 2: scan "11": i=1 same -> count=2.  flush "2"+"1" -> "21"
step 3: scan "21": i=1: '1' != '2' -> emit "1"+"2" -> count=1.  flush "1"+"1" -> "1211"

Output: "1211" ✓
```

Each iteration encodes the runs of the previous term: `"21"` contains one `'2'` followed by one `'1'`, yielding `"1211"`. Because the `else` branch triggers only on a boundary between distinct digits, the post-loop flush is essential to emit the trailing run.

## Complexity

Let $S_n$ denote the $n$-th term of the sequence and $|S_n|$ its character length.

**Time.** Asymptotically, term lengths grow by Conway's constant $\lambda \approx 1.303577$ per pass, so the geometric series $\sum_{k=1}^{n} |S_k|$ across all $n - 1$ scans is bounded by a constant multiple of the final term length:

$$
T(n) = O(\text{length of the n-th term})
$$

**Space.** Only the current term `result` and the next term `nextSequence` are held in memory at any moment:

$$
S = O(\text{term length})
$$

## Variants and Follow-Ups

- **String Compression** ([9.21](string-compression.md)): Performs run-length encoding in place over a mutable character array.
- **Interview follow-up:** "Why does the term length grow exponentially, and why is $n$ bounded at 30?" By Conway's cosmological theorem, each term grows by a factor of roughly $1.3036$ over the preceding term. At $n = 30$, the output reaches 4,462 characters, keeping total work tractable while demonstrating why unbounded $n$ quickly exhausts memory.
