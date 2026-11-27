# 11.10 Reorganize String

> **Source:** [`src/main/kotlin/google/SongShuffle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/SongShuffle.kt) (the playlist-shuffle framing) · also the classic *Reorganize String*
> **Pattern:** max-heap + cooldown window · **Core page**

## The Problem

Given a string `s`, rearrange its characters so that **no two adjacent characters are equal**, returning `""` if no valid arrangement exists. In the equivalent playlist framing, reorder songs so that the same artist never appears in consecutive positions.

- Constraints: $1 \le n \le 500$; lowercase English letters.

## Examples

```
Example 1:
Input:  s = "aab"
Output: "aba"
Explanation:
  Placing 'a' at indices 0 and 2 and 'b' between them at index 1 yields "aba",
  where no two adjacent characters are equal.

Example 2:
Input:  s = "aaab"
Output: ""
Explanation:
  The three copies of 'a' require at least 2 separator characters between them
  (count 3 > floor((4 + 1) / 2) = 2), but only one 'b' is available.
  No valid arrangement exists, so return "".
```

<figure>
<img src="../figures/ch11_reorganize_string.svg" alt="Reorganize String diagram"/>
</figure>

## Intuition: Schedule the Most Frequent Remaining Character with a One-Step Cooldown

Compare the two examples `s = "aab"` and `s = "aaab"`. In `"aab"`, the two `'a'` copies require one separator between them, and the single `'b'` fills that slot to yield `"aba"`. In `"aaab"`, the three `'a'` copies require at least two separators (`a _ a _ a`), yet only one `'b'` is available, so no valid arrangement exists. When enough separators exist, always placing the most frequent available character keeps any single letter from taking over the remaining suffix, while holding the just-placed character out for one step guarantees it cannot land next to itself.

Backtracking over character permutations explores an exponential search space, while sorting the string and interleaving halves fails when frequencies are skewed unless placements are explicitly stratified by frequency. Instead, this problem uses the same greedy simulation architecture as [11.6](task-scheduler.md), specialized to an adjacency constraint (`k = 1`, meaning a one-step gap between identical characters) rather than an arbitrary cooldown `n`.

Two structural invariants govern correctness for an input string of length $n$:

1. **Pigeonhole feasibility bound:** Let $c$ be the count of the most frequent character in `s`. Separating all $c$ copies requires at least $c - 1$ distinct separator slots drawn from the remaining $n - c$ characters:
   $$
   c - 1 \le n - c \iff c \le \left\lfloor \frac{n + 1}{2} \right\rfloor.
   $$
   In the algorithm, this inequality translates into a single upfront guard: if `maxCount > (n + 1) / 2`, the function returns `""` immediately without constructing the heap.
2. **Greedy frequency-balance invariant:** At every step, popping the available character with the highest remaining count from a max-heap decrements the dominant frequency, and pushing that character into a FIFO cooldown queue `wait` of capacity `k = 1` withholds it for exactly one placement before releasing it back to the heap (when its remaining count is still positive). Whenever the pigeonhole bound holds initially, each greedy step preserves the bound on the remaining characters with the cooled character excluded for one step, ensuring that the max-heap never empties before all $n$ characters are emitted.

<div class="callout keyidea">
<span class="label">Key idea</span>

A valid rearrangement exists if and only if $\max_c \text{count}[c] \le \lfloor (n + 1) / 2 \rfloor$. Pairing a max-heap of remaining counts with a FIFO cooldown window of size `k = 1` greedily reduces the dominant frequency at every step and constructs a valid string without backtracking.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

The feasibility ceiling must be computed as `(n + 1) / 2` (using integer division), *not* `n / 2`: for odd-length inputs such as `"aba"` ($n = 3$), a character appearing twice is valid because it occupies both endpoints (`2 <= (3 + 1) / 2`). In addition, a character released from the cooldown queue must be pushed back into the heap *only* when its remaining count is strictly positive; otherwise zero-count entries would loop indefinitely.

</div>

### State Progression

Tracing `s = "aaabbcc"` ($n = 7$, pigeonhole limit `(7 + 1) / 2 = 4`, initial counts `{a: 3, b: 2, c: 2}`):

| Step | Max-Heap before | Popped | `result` | Cooldown Queue `wait` | Released to Heap |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `[(3,a), (2,b), (2,c)]` | `(3,a)` | `"a"` | `[(2,a)]` | none (`size <= 1`) |
| `2` | `[(2,b), (2,c)]` | `(2,b)` | `"ab"` | `[(1,b)]` | `(2,a)` re-enters heap |
| `3` | `[(2,a), (2,c)]` | `(2,a)` | `"aba"` | `[(1,a)]` | `(1,b)` re-enters heap |
| `4` | `[(2,c), (1,b)]` | `(2,c)` | `"abac"` | `[(1,c)]` | `(1,a)` re-enters heap |
| `5` | `[(1,a), (1,b)]` | `(1,a)` | `"abaca"` | `[(0,a)]` | `(1,c)` re-enters heap |
| `6` | `[(1,b), (1,c)]` | `(1,b)` | `"abacab"` | `[(0,b)]` | `(0,a)` discarded |
| `7` | `[(1,c)]` | `(1,c)` | `"abacabc"` | `[(0,c)]` | `(0,b)` discarded |

```
heap: all (char, count), max by count
result = []; waitQueue = deque()
while heap not empty:
    current = heap.poll()                  # most frequent remaining
    result += current.char; current.count--
    waitQueue.offerLast(current)
    if waitQueue.size > k:                 # cooldown expired
        released = waitQueue.pollFirst()
        if released.count > 0: heap.offer(released)
return result if its length == s.length else ""
```

## Approach 1: Sort-and-Weave or Backtracking

Interleaving sorted halves fails on uneven frequency distributions unless carefully indexed by frequency, and backtracking explores an exponential search space.

## Approach 2: Max-Heap with Cooldown Window (Optimal)

```kotlin
import java.util.*

data class Song(val artist: String, val title: String)

/**
 * @param playlist list of songs
 * @param k        minimum gap between same-artist songs
 * @return         a shuffled playlist with the gap enforced, or a shorter list if impossible
 */
fun shufflePlaylist(playlist: List<Song>, k: Int = 1): List<Song> {
    val result = mutableListOf<Song>()

    // 1. Group songs by artist, in FIFO order per artist
    val artistMap = playlist.groupBy { it.artist }
        .mapValues { (_, songs) -> ArrayDeque(songs) }


    // Pigeonhole: the most frequent artist needs a separator between every pair
    val maxCount = artistMap.values.maxOf { it.size }
    if (maxCount > (playlist.size + 1) / 2) return emptyList()   // impossible
    // 2. Max-heap of artists, keyed by remaining song count
    val maxHeap = PriorityQueue<String>(compareByDescending { artistMap[it]?.size ?: 0 })
    maxHeap.addAll(artistMap.keys)

    // 3. Cooldown window: enforces the gap of k between same-artist songs
    val waitQueue: Deque<String> = ArrayDeque()

    while (maxHeap.isNotEmpty()) {
        val currentArtist = maxHeap.poll()                 // most songs remaining: schedule now
        artistMap[currentArtist]?.pollFirst()?.let { result.add(it) }

        waitQueue.offerLast(currentArtist)
        if (waitQueue.size > k) {                          // cooldown expired for the front
            val releasedArtist = waitQueue.pollFirst()
            if (artistMap[releasedArtist]?.isNotEmpty() == true) {
                maxHeap.offer(releasedArtist)              // back in contention
            }
        }
    }
    return result
}
```

```java
import java.util.*;

public class ReorganizeString {
    /**
     * @param s input string
     * @return  rearrangement with no equal adjacent characters, or ""
     */
    public String reorganizeString(String s) {
        int[] count = new int[26];

        for (char c : s.toCharArray()) count[c - 'a']++;

        int maxCount = 0;

        for (int c : count) maxCount = Math.max(maxCount, c);
        if (maxCount > (s.length() + 1) / 2) return "";    // pigeonhole: impossible

        PriorityQueue<Character> heap = new PriorityQueue<>(
            (a, b) -> count[b - 'a'] != count[a - 'a']
                    ? count[b - 'a'] - count[a - 'a'] : a - b);   // max by count
        for (char c = 'a'; c <= 'z'; c++) if (count[c - 'a'] > 0) heap.offer(c);

        StringBuilder result = new StringBuilder();
        ArrayDeque<Character> wait = new ArrayDeque<>();

        while (!heap.isEmpty()) {
            char c = heap.poll();                        // most frequent remaining
            result.append(c);
            count[c - 'a']--;

            wait.offerLast(c);
            if (wait.size() > 1) {                       // cooldown of 1 expired
                char released = wait.pollFirst();
                if (count[released - 'a'] > 0) heap.offer(released);
            }
        }

        return result.length() == s.length() ? result.toString() : "";
    }
}
```

```cpp
#include <algorithm>
#include <queue>
#include <string>
#include <vector>

class ReorganizeString {
public:
    /**
     * @param s input string
     * @return  rearrangement with no equal adjacent characters, or ""
     */
    std::string reorganizeString(std::string s) {
        std::vector<int> count(26, 0);

        for (char c : s) count[c - 'a']++;

        int maxCount = *std::max_element(count.begin(), count.end());
        if (maxCount > (int)(s.size() + 1) / 2) return "";   // pigeonhole: impossible

        auto cmp = [&](char a, char b) { return count[a - 'a'] < count[b - 'a']; };
        std::priority_queue<char, std::vector<char>, decltype(cmp)> heap(cmp);

        for (char c = 'a'; c <= 'z'; c++) if (count[c - 'a'] > 0) heap.push(c);

        std::string result;
        std::queue<char> wait;

        while (!heap.empty()) {
            char c = heap.top(); heap.pop();             // most frequent remaining
            result += c;
            count[c - 'a']--;

            wait.push(c);
            if (wait.size() > 1) {                       // cooldown of 1 expired
                char released = wait.front(); wait.pop();
                if (count[released - 'a'] > 0) heap.push(released);
            }
        }

        return result.size() == s.size() ? result : "";
    }
};
```

```python
import heapq

def reorganize_string(s: str) -> str:
    """
    @param s: input string
    @return:  rearrangement with no equal adjacent characters, or ""
    """
    count = {}

    for c in s:
        count[c] = count.get(c, 0) + 1

    if max(count.values()) > (len(s) + 1) // 2:
        return ""                             # pigeonhole: impossible

    heap = [(-cnt, c) for c, cnt in count.items()]   # max-heap by count (negated)
    heapq.heapify(heap)
    wait = []                                 # cooldown window

    result = []

    while heap:
        neg_cnt, c = heapq.heappop(heap)      # most frequent remaining
        result.append(c)

        wait.append((neg_cnt + 1, c))         # one copy consumed
        if len(wait) > 1:                     # cooldown of 1 expired
            released = wait.pop(0)
            if released[0] < 0:
                heapq.heappush(heap, released)

    return "".join(result) if len(result) == len(s) else ""
```

```rust
use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, VecDeque};

impl Solution {
    /// @param s input string
    /// @return  rearrangement with no equal adjacent characters, or ""
    pub fn reorganize_string(s: String) -> String {
        let mut count: HashMap<char, i32> = HashMap::new();

        for c in s.chars() {
            *count.entry(c).or_insert(0) += 1;
        }

        let max_count = count.values().max().map_or(0, |&v| v);
        if max_count > (s.len() as i32 + 1) / 2 {
            return String::new();
        }

        let mut heap: BinaryHeap<(i32, Reverse<char>)> = count
            .into_iter()
            .map(|(c, n)| (n, Reverse(c)))
            .collect();
        let mut wait: VecDeque<(i32, Reverse<char>)> = VecDeque::new();
        let mut result = String::with_capacity(s.len());

        while let Some((n, Reverse(c))) = heap.pop() {
            result.push(c);
            wait.push_back((n - 1, Reverse(c)));

            if wait.len() > 1 {
                if let Some(released) = wait.pop_front() {
                    if released.0 > 0 {
                        heap.push(released);
                    }
                }
            }
        }
        if result.len() == s.len() { result } else { String::new() }
    }
}
```

## Dry Run

**Input:** `s = "aab"` (in playlist terms: artist A twice, artist B once).

```
counts: {a:2, b:1}.  pigeonhole: 2 > (3+1)/2 = 2? no -> proceed.
heap: [(2,a),(1,b)] (max by count).  wait = []

pop (2,a) -> result="a".  wait=[a(1)].  size 1, not > 1.
pop (1,b) -> result="ab". wait=[a(1),b(0)].  size 2 > 1 -> release 'a' (1 left) -> heap.
pop (1,a) -> result="aba". wait=[b(0),a(0)].  size 2 > 1 -> release 'b' (0 left) -> gone.
heap empty.  result "aba" == len 3 -> Output: "aba"
```

Now consider `s = "aaab"`: the frequencies are `{a: 3, b: 1}`. The pigeonhole check `3 > (4 + 1) / 2 = 2` triggers before scheduling begins and returns `""`. Without that upfront bound, a queue check on `wait.len() > 1` would terminate early with `"aba"` (length 3 < 4), and checking the bound first makes the impossibility condition explicit in $O(n)$ time.

## Complexity

Let $n$ be the length of `s` and let $|\Sigma|$ be the number of distinct characters (at most 26 for lowercase English letters).

**Time.** Each of the $n$ emitted characters triggers at most one heap extraction and one re-insertion, costing $O(\log n)$ in general (or $O(\log |\Sigma|) = O(1)$ per step for a fixed alphabet, giving $O(n)$):

$$
T(n) = O(n \log n)
$$

**Space.** The output buffer, frequency table, priority queue, and cooldown queue use linear space in $n$:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Task Scheduler** ([11.6](task-scheduler.md)): uses the same max-heap and cooldown mechanism to count total intervals including idles; here `k = 1` is the minimal cooldown.
- **Rearrange String K Distance Apart:** generalizes the cooldown window to an arbitrary gap `k > 1` using the same engine.
- **Interview follow-up:** "Why does the pigeonhole bound $\lfloor (n + 1) / 2 \rfloor$ decide impossibility?" A character occurring $c$ times requires at least $c - 1$ non-identical separators between consecutive copies. Those separators must come from the remaining $n - c$ characters, giving $c - 1 \le n - c \iff c \le (n + 1) / 2$. Exceeding this bound makes any valid arrangement impossible regardless of scheduling strategy.
