# 9.9 Number Of Matching Subsequences

> **Source:** [`src/main/kotlin/string/CountNumberOfWordsWhichAreSubSequence.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/CountNumberOfWordsWhichAreSubSequence.kt)
> **Pattern:** 26 buckets of word-states · **Core page**

## The Problem

Given a string `s` and an array of strings `words`, return the number of elements `words[i]` that are a **subsequence** of `s`. A string `w` is a subsequence of `s` if `w` can be formed by deleting zero or more characters from `s` without changing the relative order of the remaining characters. If duplicate words appear in `words`, each matching occurrence is counted separately.

- Constraints: $1 \le |s| \le 5 \times 10^4$; $1 \le |\text{words}| \le 5000$; $1 \le |\text{words}[i]| \le 50$; lowercase English letters only.

## Examples

```
Input:  s = "abcde", words = ["a", "bb", "acd", "ace"]
Output: 3
Explanation: Checking each word against s = "abcde":
             - "a"   -> matches at index [0]       (subsequence)
             - "bb"  -> s contains only one 'b'    (not a subsequence)
             - "acd" -> matches at indices [0,2,3] (subsequence)
             - "ace" -> matches at indices [0,2,4] (subsequence)
             Total matching subsequences = 3.
```

```
Input:  s = "dsahjpjauf", words = ["ahjpjau", "ja", "ahbwzgqnuk", "tnmlanowax"]
Output: 2
Explanation: Checking each word against s = "dsahjpjauf":
             - "ahjpjau"    -> matches at indices [2,3,4,5,6,7,8] (subsequence)
             - "ja"         -> matches at indices [4,7]           (subsequence)
             - "ahbwzgqnuk" -> 'b' does not occur in s            (not a subsequence)
             - "tnmlanowax" -> 't' does not occur in s            (not a subsequence)
             Total matching subsequences = 2.
```

<figure>
<img src="../figures/ch09_number_of_matching_subsequences.svg" alt="Number of Matching Subsequences diagram"/>
</figure>

## Intuition: Bucket-Indexed State Machine

Picture 26 waiting rooms labeled `'a'` through `'z'`. For `s = "abcde"` and `words = ["a", "bb", "acd", "ace"]`, `"a"`, `"acd"`, and `"ace"` start in room `'a'` (each needing `'a'` next), while `"bb"` starts in room `'b'`. When the scan reads `'a'` from `s`, only room `'a'` opens: `"a"` finishes and increments the match count, while `"acd"` and `"ace"` advance to their next letter and move into room `'c'`. Next, reading `'b'` advances `"bb"` past its first `'b'` and places it back in room `'b'` to wait for a second `'b'` that never arrives.

Let $|s|$ be the length of `s`, $|\text{words}|$ be the number of candidate words, and $\sum |w|$ be the total number of characters across all words in `words`. Running the single-word two-pointer check ([9.17](is-subsequence.md)) independently for each query word scans the entire string `s` once per word, costing $O(|\text{words}| \cdot |s|)$ time. When $|s| = 5 \times 10^4$ and $|\text{words}| = 5000$, this baseline executes up to $2.5 \times 10^8$ character comparisons because it repeatedly inspects characters of `s` that are irrelevant to most words.

Inverting the outer loop eliminates every redundant scan of `s`. Instead of matching one word at a time against `s`, the algorithm advances all words in lockstep during a **single pass** over `s`. Because each active word `w` has a unique next unmatched character `w[charIndex]`, all active `(wordIndex, charIndex)` states are partitioned into 26 FIFO queues (`waiting[0..25]`) indexed by that next required character. When the scan reads character `c` from `s`, only the states currently residing in `waiting[c - 'a']` are dequeued and advanced by one character (either incrementing `count` upon completion or re-enqueuing into `waiting[nextChar - 'a']`), leaving the other 25 buckets untouched in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Indexing active `(wordIndex, charIndex)` states by their next required character turns subsequence matching into an event-driven 26-bucket state machine. Each character of `s` is inspected once and each character of every word triggers at most one enqueue-dequeue transition, reducing complexity from $O(|\text{words}| \cdot |s|)$ to $O(|s| + \sum |w|)$.

</div>

<div class="callout warn">
<span class="label">Warning</span>

Snapshotting `currentQueue.size` before popping from `waiting[c - 'a']` is mandatory. If a word contains consecutive identical characters (such as `"bb"`), advancing its first `'b'` immediately re-enqueues `(wordIndex, 1)` back into bucket `'b'`. Without a fixed iteration count, the same character `'b'` in `s` would dequeue and advance the word twice, producing false positives.

</div>

Tracing `s = "abcde"` with `words = ["a", "bb", "acd", "ace"]` shows how states migrate across buckets and how `"bb"` stays blocked after its first `'b'`:

| Step | Char `c` | Snapshot of `waiting[c]` | Transitions Performed | Non-Empty Buckets After Step | `count` |
|---|---|---|---|---|---|
| Init | None | None | Bucket by `word[0]` | `a:[(0,0),(2,0),(3,0)]`, `b:[(1,0)]` | `0` |
| 1 | `'a'` | `[(0,0), (2,0), (3,0)]` | `"a"` completes; `"acd"` -> `c`; `"ace"` -> `c` | `b:[(1,0)]`, `c:[(2,1),(3,1)]` | `1` |
| 2 | `'b'` | `[(1,0)]` | `"bb"` advances to `charIndex=1`, re-queued in `b` | `b:[(1,1)]`, `c:[(2,1),(3,1)]` | `1` |
| 3 | `'c'` | `[(2,1), (3,1)]` | `"acd"` -> `d`; `"ace"` -> `e` | `b:[(1,1)]`, `d:[(2,2)]`, `e:[(3,2)]` | `1` |
| 4 | `'d'` | `[(2,2)]` | `"acd"` completes | `b:[(1,1)]`, `e:[(3,2)]` | `2` |
| 5 | `'e'` | `[(3,2)]` | `"ace"` completes | `b:[(1,1)]` (unmatched) | `3` |

<figure>
<img src="../figures/ch09_number_of_matching_subsequences_trace.svg" alt="Number of Matching Subsequences 26-Bucket Progression Trace"/>
</figure>

Because each state advances strictly left to right along both `s` and its word, a word increments `count` if and only if all of its characters appear in `s` in order. Storing `(wordIndex, charIndex)` integer pairs avoids slicing or copying substrings on every transition.

## Approach 1: Two-Pointer Scan per Word ($O(|\text{words}| \cdot |s|)$)

Scanning `s` independently for each word is straightforward, but degrades to quadratic time when both $|s|$ and $|\text{words}|$ are large.

## Approach 2: 26-Bucket State Machine (Optimal)

```kotlin
import java.util.ArrayDeque

class CountNumberOfWordsWhichAreSubSequence {

    private data class WordState(val wordIndex: Int, val charIndex: Int)

    /**
     * @param s     the string to match against
     * @param words candidate words
     * @return      number of words that are subsequences of s
     */
    fun numMatchingSubseq(s: String, words: List<String>): Int {
        val waiting: Array<ArrayDeque<WordState>> = Array(26) { ArrayDeque<WordState>() }

        // Bucket each word by its first character
        words.forEachIndexed { wordIndex, word ->
            if (word.isNotEmpty()) {
                val firstChar = word[0]
                waiting[firstChar - 'a'].addLast(WordState(wordIndex, 0))
            }
        }

        var count = 0

        for (c in s) {
            val bucketIndex = c - 'a'
            val currentQueue = waiting[bucketIndex]

            repeat(currentQueue.size) {            // only words waiting BEFORE this char
                val state = currentQueue.removeFirst()

                val wordIndex = state.wordIndex
                val nextCharIndex = state.charIndex + 1
                val word = words[wordIndex]

                if (nextCharIndex == word.length) {
                    count++                        // word fully matched
                } else {
                    val nextChar = word[nextCharIndex]
                    waiting[nextChar - 'a'].addLast(WordState(wordIndex, nextCharIndex))
                }
            }
        }
        return count
    }
}
```

```java
import java.util.*;

public class NumberOfMatchingSubsequences {
    private record State(int wordIndex, int charIndex) {}

    /**
     * @param s     the string to match against
     * @param words candidate words
     * @return      number of words that are subsequences of s
     */
    public int numMatchingSubseq(String s, String[] words) {
        @SuppressWarnings("unchecked")
        Deque<State>[] waiting = new ArrayDeque[26];

        for (int i = 0; i < 26; i++) waiting[i] = new ArrayDeque<>();

        for (int i = 0; i < words.length; i++) {     // bucket by first character
            if (!words[i].isEmpty()) waiting[words[i].charAt(0) - 'a'].add(new State(i, 0));
        }

        int count = 0;

        for (char c : s.toCharArray()) {
            Deque<State> bucket = waiting[c - 'a'];
            int size = bucket.size();                // snapshot: only words waiting BEFORE this char

            for (int k = 0; k < size; k++) {
                State st = bucket.poll();
                int nextIdx = st.charIndex() + 1;
                if (nextIdx == words[st.wordIndex()].length()) {
                    count++;                         // word fully matched
                } else {
                    char next = words[st.wordIndex()].charAt(nextIdx);
                    waiting[next - 'a'].add(new State(st.wordIndex(), nextIdx));
                }
            }
        }

        return count;
    }
}
```

```cpp
#include <queue>
#include <string>
#include <vector>

class NumberOfMatchingSubsequences {
    struct State { int wordIndex, charIndex; };

public:
    /**
     * @param s     the string to match against
     * @param words candidate words
     * @return      number of words that are subsequences of s
     */
    int numMatchingSubseq(std::string s, std::vector<std::string>& words) {
        std::vector<std::queue<State>> waiting(26);

        for (int i = 0; i < (int)words.size(); i++) {   // bucket by first character
            if (!words[i].empty()) waiting[words[i][0] - 'a'].push({i, 0});
        }

        int count = 0;

        for (char c : s) {
            auto& bucket = waiting[c - 'a'];
            int size = bucket.size();                   // snapshot

            for (int k = 0; k < size; k++) {
                State st = bucket.front(); bucket.pop();
                int nextIdx = st.charIndex + 1;
                if (nextIdx == (int)words[st.wordIndex].size()) {
                    count++;                            // word fully matched
                } else {
                    char next = words[st.wordIndex][nextIdx];
                    waiting[next - 'a'].push({st.wordIndex, nextIdx});
                }
            }
        }

        return count;
    }
};
```

```python
from collections import defaultdict, deque

def num_matching_subseq(s: str, words: list[str]) -> int:
    """
    @param s:     the string to match against
    @param words: candidate words
    @return:      number of words that are subsequences of s
    """
    waiting = defaultdict(list)                # char -> list of (word_idx, char_idx)

    for wi, w in enumerate(words):             # bucket by first character
        if w:
            waiting[w[0]].append((wi, 0))

    count = 0

    for c in s:
        bucket = waiting[c]                    # words waiting for this char
        waiting[c] = []

        for wi, ci in bucket:
            next_idx = ci + 1
            if next_idx == len(words[wi]):
                count += 1                     # word fully matched
            else:
                waiting[words[wi][next_idx]].append((wi, next_idx))

    return count
```

```rust
use std::collections::VecDeque;

impl Solution {
    /// @param s     the string to match against
    /// @param words candidate words
    /// @return      number of words that are subsequences of s
    pub fn num_matching_subseq(s: String, words: Vec<String>) -> i32 {
        let mut waiting: [VecDeque<(usize, usize)>; 26] = std::array::from_fn(|_| VecDeque::new());

        for (wi, w) in words.iter().enumerate() {
            if let Some(&first) = w.as_bytes().first() {
                waiting[(first - b'a') as usize].push_back((wi, 0));
            }
        }

        let mut count = 0;

        for &c in s.as_bytes() {
            let bucket = std::mem::take(&mut waiting[(c - b'a') as usize]);

            for (wi, ci) in bucket {
                let next_idx = ci + 1;
                if let Some(&next) = words[wi].as_bytes().get(next_idx) {
                    waiting[(next - b'a') as usize].push_back((wi, next_idx));
                } else {
                    count += 1;
                }
            }
        }

        count
    }
}
```

## Dry Run

**Input:** `s = "abcde"`, `words = ["a","bb","acd","ace"]`.

```
waiting: 'a'->[(0,0)], 'b'->[(1,0)], 'a'->[(2,0)], 'a'->[(3,0)]

c='a': bucket [(0,0),(2,0),(3,0)]:
  (0,0): next_idx 1 == len("a")=1 -> count=1
  (2,0): next 'c' -> waiting['c'] += [(2,1)]
  (3,0): next 'c' -> waiting['c'] += [(3,1)]
c='b': bucket [(1,0)]: next 'b' -> waiting['b'] += [(1,1)]
c='c': bucket [(2,1),(3,1)]: next 'd' -> waiting['d'] += [(2,2)];  next 'e' -> waiting['e'] += [(3,2)]
c='d': bucket [(2,2)]: next_idx 3 == len("acd")=3 -> count=2
c='e': bucket [(3,2)]: next_idx 3 == len("ace")=3 -> count=3

Output: 3 ✓   ("bb" stays stuck waiting for a second 'b' that never comes)
```

Each `(wordIndex, charIndex)` state advances once per matched character: `"acd"` transitions through buckets `a`, `c`, and `d`, whereas `"bb"` remains in bucket `'b'` after matching its first `'b'` because no second `'b'` appears in `s`.

## Complexity

Let $n = |s|$ be the length of `s`, and let $w = \sum_{u \in \text{words}} |u|$ be the total number of characters across all words in `words`.

**Time.** One linear pass over the $n$ characters of `s` plus at most one enqueue-dequeue transition per character across all words:

$$
T(n, w) = O(n + \text{total word length})
$$

**Space.** Across all 26 queues, each word occupies at most one `(wordIndex, charIndex)` state at any moment:

$$
S = O(|\text{words}|)
$$

## Variants and Follow-Ups

- **Is Subsequence** (`string/IsSubsequence.kt`): the single-word special case solved by a two-pointer scan.
- **Longest Word In Dictionary:** applies related multi-word subsequence or prefix matching techniques.
- **Interview follow-up:** "Why snapshot the bucket size before processing?" Words whose next required character equals the current character `c` (such as `"aa"` or `"bb"`) are appended back into the same bucket. Processing only the initial `size` elements guarantees that newly pushed states wait for a subsequent occurrence of `c`.
