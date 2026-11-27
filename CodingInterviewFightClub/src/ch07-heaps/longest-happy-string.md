# 7.10 Longest Happy String

> **Source:** [`src/main/kotlin/heap/LongestHappyString.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/heap/LongestHappyString.kt)
> **Pattern:** max-heap with a 2-repeat cap · **Core page**

## The Problem

A string `s` is called **happy** if it satisfies three conditions: (1) `s` contains only the characters `'a'`, `'b'`, and `'c'`; (2) `s` contains at most `a` occurrences of `'a'`, at most `b` occurrences of `'b'`, and at most `c` occurrences of `'c'`; and (3) `s` does not contain `"aaa"`, `"bbb"`, or `"ccc"` as a contiguous substring. Given non-negative integers `a`, `b`, and `c`, return any happy string of **maximum possible length** (or `""` if no character can be placed). If multiple longest happy strings exist, any valid one is accepted.

- Constraints: $0 \le a, b, c \le 100$; $a + b + c > 0$.

## Examples

**Example 1:**
```
Input:  a = 1, b = 1, c = 7
Output: "ccaccbcc"
```
**Explanation:** Only `a + b = 2` non-`'c'` characters are available to separate runs of `'c'`. Because each run of `'c'` can have length at most `2`, two separators can delimit at most `3` runs of two `'c'`s (`3 * 2 = 6` copies of `'c'`), leaving one `'c'` unused. Combining `6` `'c'`s with `1` `'a'` and `1` `'b'` achieves the maximum possible length `8`, as in `"ccaccbcc"` (or `"ccbccacc"`).

**Example 2:**
```
Input:  a = 7, b = 1, c = 0
Output: "aabaa"
```
**Explanation:** With `c = 0` and only `b = 1` separator (`'b'`), `'a'` can form at most `2` runs of length `2` (one before `'b'` and one after `'b'`). At most `4` copies of `'a'` can be placed alongside `1` `'b'`, yielding maximum length `4 + 1 = 5` via `"aabaa"`.

<figure>
<img src="../figures/ch07_longest_happy_string.svg" alt="Longest Happy String diagram"/>
</figure>

## Intuition: greedy selection with a two-character run cap

Consider `a = 1, b = 1, c = 7`. Character `'c'` dominates the budget (`7` copies against `1` each of `'a'` and `'b'`), so every separator (`'a'` or `'b'`) is scarce. Placing two `'c'`s immediately (`"cc"`) uses up as much of the surplus as legal before spending a single `'a'` separator (`"cca"`), then two more `'c'`s (`"ccacc"`), then `'b'` (`"ccaccb"`), and a final `"cc"` to reach `"ccaccbcc"` (length `8`). Spending `'a'` or `'b'` earlier while `'c'` could still be appended legally would waste separators and shorten the resulting string.

More generally, let $a, b, c$ be the available counts of `'a'`, `'b'`, and `'c'`, and let $n = a + b + c$ be the total character budget. Exhaustive backtracking over three character choices per position explores up to $3^{a+b+c}$ states, which explodes exponentially even for $n = 30$. Conversely, a static round-robin alternation (`"abcabc..."`) wastes separator characters early and leaves large clusters of the dominant character stranded at the end, producing a strictly shorter string.

This problem generalizes the greedy max-heap scheduling pattern of [Task Scheduler](../ch11-greedy/task-scheduler.md) and [Reorganize String](../ch11-greedy/reorganize-string.md) by permitting runs of length up to 2 while prohibiting runs of length 3. To preserve the maximum budget of separator characters for later rounds, the algorithm must always spend the **most frequent remaining character** whenever appending it does not create a forbidden triple.

<div class="callout keyidea">
<span class="label">Key idea</span>

**Two-run greedy exchange invariant:** Maintain a max-heap of `(char, remainingCount)` entries. At each position, `pq.poll()` extracts the highest-count character. Physically, if appending it would create a third consecutive occurrence (`lastChar == char && lastCount == 2`), the algorithm holds that entry aside, pops and appends one copy of the *second-most* frequent character as a separator, and pushes the blocked entry back into `pq`. Spending the dominant character whenever legal (and spending the highest-count separator only when forced) preserves maximal balance among remaining counts and achieves maximum string length.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Do not push zero-count entries into the max-heap (either initially when `a`, `b`, or `c` is `0`, or after decrementing a count from `1` to `0`). If a zero-count character remains in the heap, the fallback branch can pop it as a phantom separator, corrupting termination and emitting invalid characters. When the blocked dominant character has no non-empty alternative in the heap, termination is exact and immediate.

</div>

Tracing `a = 1, b = 1, c = 7` demonstrates how the max-heap drains `'c'` in pairs separated by singletons `'a'` and `'b'`:

| Step | Popped Top | Trailing Run | Action | Appended | Heap After | Built Prefix |
| :---: | :---: | :---: | :--- | :---: | :--- | :--- |
| 1 | `(c, 7)` | `('', 0)` | Append `c`, push `(c, 6)` | `'c'` | `[(c,6),(a,1),(b,1)]` | `"c"` |
| 2 | `(c, 6)` | `('c', 1)` | Append `c`, push `(c, 5)` | `'c'` | `[(c,5),(a,1),(b,1)]` | `"cc"` |
| 3 | `(c, 5)` | `('c', 2)` | Blocked -> pop alt `(a, 1)`, reinsert `(c, 5)` | `'a'` | `[(c,5),(b,1)]` | `"cca"` |
| 4 | `(c, 5)` | `('a', 1)` | Append `c`, push `(c, 4)` | `'c'` | `[(c,4),(b,1)]` | `"ccac"` |
| 5 | `(c, 4)` | `('c', 1)` | Append `c`, push `(c, 3)` | `'c'` | `[(c,3),(b,1)]` | `"ccacc"` |
| 6 | `(c, 3)` | `('c', 2)` | Blocked -> pop alt `(b, 1)`, reinsert `(c, 3)` | `'b'` | `[(c,3)]` | `"ccaccb"` |
| 7..8 | `(c, 3), (c, 2)` | `('b', 1)` -> `('c', 2)` | Append `'c'`, `'c'`; next step blocked with empty heap -> stop | `'c'`, `'c'` | `[(c,1)]` -> stop | `"ccaccbcc"` |

The complete loop follows directly from this transition:

```
heap of (letter, count), max by count
lastChar, lastCount (consecutive run length of lastChar)
while heap not empty:
    (char, count) = poll
    if lastChar == char && lastCount == 2:
        if heap empty: break                    # no legal character remains
        (altChar, altCount) = poll              # select second-most frequent
        append altChar; push altChar back if altCount > 1
        push (char, count) back                 # reinsert the temporarily blocked character
        lastChar = altChar; lastCount = 1
    else:
        append char; push back if count > 1
        if lastChar == char: lastCount++ else { lastChar = char; lastCount = 1 }
```

Because the heap holds at most 3 distinct characters, every push and pop takes $O(\log 3) = O(1)$ time, yielding $O(a + b + c)$ total time.

## Approach 1: Closed-form frequency construction ($O(n)$)

Constructing the string via explicit case analysis on the sorted counts is $O(n)$ but error-prone compared to the priority-queue formulation.

## Approach 2: Max-heap with two-run fallback (optimal)

```kotlin
import java.util.*

class LongestHappyString {
    /**
     * @param a count of 'a'
     * @param b count of 'b'
     * @param c count of 'c'
     * @return  the longest happy string
     */
    fun longestDiverseString(a: Int, b: Int, c: Int): String {
        val pq = PriorityQueue<Pair<Char, Int>> { p1, p2 -> p2.second - p1.second }

        if (a > 0) pq.offer('a' to a)
        if (b > 0) pq.offer('b' to b)
        if (c > 0) pq.offer('c' to c)

        return buildString {
            var lastChar = ' '
            var lastCount = 0

            while (pq.isNotEmpty()) {
                val (char, count) = pq.poll()

                // Two consecutive already: must use the second-highest count character
                if (lastChar == char && lastCount == 2) {
                    if (pq.isEmpty()) break

                    val (altChar, altCount) = pq.poll()
                    append(altChar)
                    lastChar = altChar
                    lastCount = 1

                    if (altCount > 1) pq.offer(altChar to altCount - 1)
                    pq.offer(char to count)          // the blocked char returns
                } else {
                    append(char)
                    pq.offer(char to count - 1)

                    if (lastChar == char) lastCount++
                    else { lastChar = char; lastCount = 1 }
                }
            }
        }.toString()
    }
}
```

```java
import java.util.*;

public class LongestHappyString {
    /**
     * @param a count of 'a'
     * @param b count of 'b'
     * @param c count of 'c'
     * @return  the longest happy string
     */
    public String longestDiverseString(int a, int b, int c) {
        PriorityQueue<int[]> pq = new PriorityQueue<>((x, y) -> y[1] - x[1]);   // char, count
        if (a > 0) pq.offer(new int[]{'a', a});
        if (b > 0) pq.offer(new int[]{'b', b});
        if (c > 0) pq.offer(new int[]{'c', c});

        StringBuilder sb = new StringBuilder();
        char last = ' ';
        int run = 0;

        while (!pq.isEmpty()) {
            int[] top = pq.poll();

            if (last == (char) top[0] && run == 2) {
                if (pq.isEmpty()) break;
                int[] alt = pq.poll();                    // second-most frequent
                sb.append((char) alt[0]);
                last = (char) alt[0];
                run = 1;
                if (alt[1] > 1) pq.offer(new int[]{alt[0], alt[1] - 1});
                pq.offer(top);                            // the blocked char returns
            } else {
                sb.append((char) top[0]);
                if (top[1] > 1) pq.offer(new int[]{top[0], top[1] - 1});
                if (last == (char) top[0]) run++;
                else { last = (char) top[0]; run = 1; }
            }
        }

        return sb.toString();
    }
}
```

```cpp
#include <queue>
#include <string>

class LongestHappyString {
public:
    /**
     * @param a count of 'a'
     * @param b count of 'b'
     * @param c count of 'c'
     * @return  the longest happy string
     */
    std::string longestDiverseString(int a, int b, int c) {
        auto cmp = [](auto& x, auto& y) { return x.second < y.second; };
        std::priority_queue<std::pair<char, int>,
            std::vector<std::pair<char, int>>, decltype(cmp)> pq(cmp);

        if (a) pq.push({'a', a});
        if (b) pq.push({'b', b});
        if (c) pq.push({'c', c});

        std::string result;
        char last = ' ';
        int run = 0;

        while (!pq.empty()) {
            auto [ch, cnt] = pq.top(); pq.pop();

            if (last == ch && run == 2) {
                if (pq.empty()) break;
                auto [alt, altCnt] = pq.top(); pq.pop();   // second-most frequent
                result += alt;
                last = alt;
                run = 1;
                if (altCnt > 1) pq.push({alt, altCnt - 1});
                pq.push({ch, cnt});                        // the blocked char returns
            } else {
                result += ch;
                if (cnt > 1) pq.push({ch, cnt - 1});
                if (last == ch) run++;
                else { last = ch; run = 1; }
            }
        }

        return result;
    }
};
```

```python
import heapq

def longest_diverse_string(a: int, b: int, c: int) -> str:
    """
    @param a: count of 'a'
    @param b: count of 'b'
    @param c: count of 'c'
    @return:  the longest happy string
    """
    heap = []

    for ch, cnt in (("a", a), ("b", b), ("c", c)):
        if cnt:
            heapq.heappush(heap, (-cnt, ch))

    result = []
    last, run = "", 0

    while heap:
        cnt, ch = heapq.heappop(heap)
        if last == ch and run == 2:
            if not heap:
                break
            alt_cnt, alt = heapq.heappop(heap)   # second-most frequent
            result.append(alt)
            last, run = alt, 1
            if alt_cnt + 1 < 0:
                heapq.heappush(heap, (alt_cnt + 1, alt))
            heapq.heappush(heap, (cnt, ch))      # the blocked char returns
        else:
            result.append(ch)
            if cnt + 1 < 0:
                heapq.heappush(heap, (cnt + 1, ch))
            if last == ch:
                run += 1
            else:
                last, run = ch, 1

    return "".join(result)
```

```rust
use std::collections::BinaryHeap;

impl Solution {
    /// @param a count of 'a'
    /// @param b count of 'b'
    /// @param c count of 'c'
    /// @return  the longest happy string
    pub fn longest_diverse_string(a: i32, b: i32, c: i32) -> String {
        let mut heap: BinaryHeap<(i32, char)> = [(a, 'a'), (b, 'b'), (c, 'c')]
            .into_iter()
            .filter(|&(cnt, _)| cnt > 0)
            .collect();

        let mut result = String::new();
        let (mut last, mut run) = (' ', 0);

        while let Some((cnt, ch)) = heap.pop() {
            if last == ch && run == 2 {
                let Some((alt_cnt, alt)) = heap.pop() else { break; };
                result.push(alt);
                (last, run) = (alt, 1);
                if alt_cnt > 1 { heap.push((alt_cnt - 1, alt)); }
                heap.push((cnt, ch));
            } else {
                result.push(ch);
                if cnt > 1 { heap.push((cnt - 1, ch)); }
                if last == ch { run += 1; } else { (last, run) = (ch, 1); }
            }
        }

        result
    }
}
```

## Dry run

**Input:** `a = 1, b = 1, c = 7`.

```
heap: c(7), a(1), b(1);  last = ' ', run = 0
pop c(7): run < 2 -> append 'c', push c(6), last = 'c', run = 1
pop c(6): run < 2 -> append 'c', push c(5), last = 'c', run = 2
pop c(5): run == 2 (capped) -> pop alt a(1): append 'a', push c(5), last = 'a', run = 1
pop c(5): run < 2 -> append 'c', push c(4), last = 'c', run = 1
pop c(4): run < 2 -> append 'c', push c(3), last = 'c', run = 2
pop c(3): run == 2 (capped) -> pop alt b(1): append 'b', push c(3), last = 'b', run = 1
pop c(3): append 'c', push c(2), run = 1
pop c(2): append 'c', push c(1), run = 2
pop c(1): run == 2 (capped) -> heap empty -> break

Output: "ccaccbcc" (length 8, no triple)
```

After each pair `"cc"`, the run cap forces a separator (`'a'`, then `'b'`), and the deferred `'c'` immediately re-enters the heap. When only `'c'` remains at run length 2, the loop terminates cleanly.

## Complexity

Let $n = a + b + c$ be the total number of available characters.

**Time.** Each appended character incurs $O(\log 3) = O(1)$ heap work:

$$
T(n) = O(n \log 3) = O(n)
$$

In the algorithm, the heap contains at most 3 distinct letter entries, so every `poll` and `offer` per output character performs constant work.

**Space.** The heap holds at most 3 entries; the output string requires linear space:

$$
S(n) = O(n)
$$

Auxiliary priority-queue memory is $O(1)$, while the constructed `StringBuilder` grows linearly with output length up to $n$.

## Variants and follow-ups

- **Reorganize String** ([11.10](../ch11-greedy/reorganize-string.md)): restricts consecutive runs to length 1 (`cooldown = 1`).
- **Task Scheduler** ([11.6](../ch11-greedy/task-scheduler.md)): generalizes separation to an arbitrary cooldown window $k$.
- **Why the second-most frequent fallback is optimal:** When the dominant character is capped, any legal continuation must use a distinct character. Selecting the next most frequent distinct character maximizes remaining diversity and minimizes the risk of stranding a large single-character surplus at the end.
