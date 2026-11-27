# 9.21 String Compression

> **Source**: [`src/main/kotlin/string/StringCompression.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/string/StringCompression.kt)
> **Pattern**: run-length in place · **Core page**

## The Problem

Given an array of characters `chars`, compress it **in place** using $O(1)$ extra space via run-length encoding and return the new logical length. For each maximal contiguous run of identical characters: if the run has length `1`, write only the character; if the run has length $k > 1$, write the character followed by the decimal digits of $k$ (for example, a run of `12` `'b'`s is written as `'b'`, `'1'`, `'2'` across three array slots). Characters beyond the returned length may be ignored.

- Constraints: $1 \le n \le 2000$; each `chars[i]` is a lowercase/uppercase English letter, digit, or symbol.

## Examples

```
Input:  chars = ["a", "a", "b", "b", "c", "c", "c"]
Output: 6
Explanation: The runs are "aa" (len 2 -> "a2"), "bb" (len 2 -> "b2"), and "ccc" (len 3 -> "c3").
             The first 6 elements of chars are overwritten in place with ["a", "2", "b", "2", "c", "3"],
             so the returned length is 6.
```

```
Input:  chars = ["a", "b", "b", "b", "b", "b", "b", "b", "b", "b", "b", "b", "b"]
Output: 4
Explanation: The runs are "a" (len 1 -> "a", count omitted) and 12 consecutive 'b's (len 12 -> "b12").
             Writing the multi-digit count as separate characters overwrites chars[0..3] with
             ["a", "b", "1", "2"], returning length 4.
```

<figure>
<img src="../figures/ch09_string_compression.svg" alt="String Compression diagram"/>
</figure>

## Intuition: Read Pointer, Write Pointer, and Run Counter

Consider `chars = ["a","a","b","b","c","c","c"]`. Imagine two cursors moving left to right over the same array: a fast read pointer `i` scans ahead to measure each maximal run (`"aa"` has length `2`, `"bb"` has length `2`, `"ccc"` has length `3`), while a trailing write pointer `writeIndex` overwrites the front of `chars` with `'a','2'`, then `'b','2'`, then `'c','3'`. Because `"ccc"` occupies `3` input slots but writes only `2` characters (`'c'` and `'3'`), `writeIndex` lags behind `i` and never collides with unread characters.

Let $n$ denote the length of `chars`. A straightforward baseline allocates an auxiliary string builder or output buffer, appends each character and its run length, and copies the result back into `chars`. Although linear in time, materializing a separate buffer violates the $O(1)$ auxiliary-space requirement and incurs $O(n)$ heap allocation overhead.

In-place compression avoids auxiliary buffers by maintaining those two monotonic cursors directly over `chars`: the read pointer `i` counts each maximal run into `count`, and `writeIndex` emits the character followed by the decimal digits of `count` whenever `count > 1`:

```kotlin
var writeIndex = 0
var i = 0

while (i < chars.size) {
    val ch = chars[i]
    var count = 0

    while (i < chars.size && chars[i] == ch) { i++; count++ }

    chars[writeIndex++] = ch
    if (count > 1) {
        for (digit in count.toString()) chars[writeIndex++] = digit
    }
}
return writeIndex
```

**Why is in-place overwriting safe?** Let $k \ge 1$ denote the length of a single maximal run of identical characters. Each encoded run occupies at most as many slots as the original run itself: a singleton run ($k = 1$) writes $1$ character, and a multi-character run ($k \ge 2$) writes $1$ character plus $\lfloor \log_{10} k \rfloor + 1$ decimal digits for `count`, totaling $2 + \lfloor \log_{10} k \rfloor$ slots. Because $2 + \lfloor \log_{10} k \rfloor \le k$ holds for every integer $k \ge 2$ (with equality at $k = 2$ and strict inequality for all $k \ge 3$), `writeIndex` advances by at most as many slots as `i` just consumed on every run, preserving the loop invariant `writeIndex <= i`. Consequently, writing at `chars[writeIndex]` never overwrites unread characters at or beyond `i`, matching the write-pointer discipline of [Remove Duplicates From Sorted Array (3.18)](../ch03-arrays/remove-duplicates-from-sorted-array.md).

<div class="callout keyidea">
<span class="label">Key idea</span>

Run-length encoding with omitted singleton counts is non-expanding on every maximal run: a run of length $k$ emits at most $k$ characters ($1$ when $k = 1$, and $2 + \lfloor \log_{10} k \rfloor \le k$ when $k \ge 2$). This non-expansion property preserves the invariant $\text{writeIndex} \le i$ across the entire traversal, enabling single-pass in-place compaction in $O(1)$ auxiliary space.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

Two boundary conditions can break correctness if mishandled. First, runs of length $1$ must omit the count; emitting `'1'` after a singleton character would write $2$ characters for $1$ input slot and violate the $\text{writeIndex} \le i$ invariant. Second, multi-digit counts ($k \ge 10$) must be written one decimal digit per array slot (for example, $k = 12$ writes `'1'` followed by `'2'`).

</div>

Tracing `chars = ["a","a","b","b","c","c","c"]` demonstrates how `writeIndex` trails `i` after each maximal run:

| Step | Run `(ch, count)` | `i` (start $\to$ end) | `writeIndex` (start $\to$ end) | Emitted tokens | `chars[0..writeIndex)` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `('a', 2)` | `0 -> 2` | `0 -> 2` | `'a'`, `'2'` | `["a","2"]` |
| 2 | `('b', 2)` | `2 -> 4` | `2 -> 4` | `'b'`, `'2'` | `["a","2","b","2"]` |
| 3 | `('c', 3)` | `4 -> 7` | `4 -> 6` | `'c'`, `'3'` | `["a","2","b","2","c","3"]` |

## Approach 1: Auxiliary String Builder

Building the compressed representation in a separate string buffer and copying it back into `chars` is straightforward, but it requires $O(n)$ auxiliary memory rather than operating in place.

## Approach 2: In-Place Run-Length Encoding (Optimal)

```kotlin
class StringCompression {
    /**
     * @param chars character array
     * @return      compressed length (chars mutated in place)
     */
    fun compress(chars: CharArray): Int {
        var writeIndex = 0
        var i = 0

        while (i < chars.size) {
            val ch = chars[i]
            var count = 0

            while (i < chars.size && chars[i] == ch) {
                i++
                count++
            }

            chars[writeIndex++] = ch
            if (count > 1) {
                for (digit in count.toString()) {
                    chars[writeIndex++] = digit
                }
            }
        }
        return writeIndex
    }
}
```

```java
public class StringCompression {
    /**
     * @param chars character array
     * @return      compressed length (chars mutated in place)
     */
    public int compress(char[] chars) {
        int write = 0, i = 0;

        while (i < chars.length) {
            char ch = chars[i];
            int count = 0;

            while (i < chars.length && chars[i] == ch) { i++; count++; }

            chars[write++] = ch;
            if (count > 1) {
                for (char d : Integer.toString(count).toCharArray()) chars[write++] = d;
            }
        }

        return write;
    }
}
```

```cpp
#include <vector>
#include <string>

class StringCompression {
public:
    /**
     * @param chars character array
     * @return      compressed length (chars mutated in place)
     */
    int compress(std::vector<char>& chars) {
        int write = 0, i = 0;

        while (i < (int)chars.size()) {
            char ch = chars[i];
            int count = 0;

            while (i < (int)chars.size() && chars[i] == ch) { i++; count++; }

            chars[write++] = ch;
            if (count > 1) {
                for (char d : std::to_string(count)) chars[write++] = d;
            }
        }

        return write;
    }
};
```

```python
def compress(chars: list[str]) -> int:
    """
    @param chars: character array
    @return:      compressed length (chars mutated in place)
    """
    write = i = 0

    while i < len(chars):
        ch = chars[i]
        count = 0

        while i < len(chars) and chars[i] == ch:
            i += 1
            count += 1

        chars[write] = ch
        write += 1
        if count > 1:
            for d in str(count):
                chars[write] = d
                write += 1

    return write
```

```rust
impl Solution {
    /// @param chars character array
    /// @return      compressed length (chars mutated in place)
    pub fn compress(chars: &mut Vec<char>) -> i32 {
        let mut write = 0;
        let mut i = 0;

        while i < chars.len() {
            let ch = chars[i];
            let mut count = 0;

            while i < chars.len() && chars[i] == ch {
                i += 1;
                count += 1;
            }

            chars[write] = ch;
            write += 1;
            if count > 1 {
                for d in count.to_string().chars() {
                    chars[write] = d;
                    write += 1;
                }
            }
        }
        write as i32
    }
}
```

## Dry Run

**Input:** `chars = ["a","a","b","b","c","c","c"]`.

```
run 'a' x2: write 'a', '2'.  chars[0..1] = a,2.  write=2.
run 'b' x2: write 'b', '2'.  write=4.
run 'c' x3: write 'c', '3'.  write=6.

Output: 6, chars[0..5] = "a2b2c3" ✓
```

## Complexity

Let $n$ be the length of the input array `chars`.

**Time.** Both pointers traverse the array at most once:

$$
T(n) = O(n)
$$

The read pointer `i` visits each of the $n$ elements exactly once, and `writeIndex` writes at most $n$ characters in total.

**Space.** Compression occurs in place using constant auxiliary space (at most $4$ decimal digits for `count` when $n \le 2000$):

$$
S(n) = O(1)
$$

Only the scalar indices `i`, `writeIndex`, `count`, and the short digit string for a single run count are held at any moment.

## Variants and Follow-Ups

- **Remove Duplicates From Sorted Array** ([3.18](../ch03-arrays/remove-duplicates-from-sorted-array.md)): the foundational read/write pointer compaction pattern.
- **Interview follow-up:** *Why can the write pointer never overwrite unread input?* Every encoded run of length $k$ writes at most $k$ characters ($1$ when $k = 1$, and $1 + \lfloor \log_{10} k \rfloor + 1 \le k$ for all $k \ge 2$), so `write <= i` holds after every run.
