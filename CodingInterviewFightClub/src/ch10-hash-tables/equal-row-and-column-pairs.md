# 10.18 Equal Row And Column Pairs

> **Source:** [`src/main/kotlin/array/hashtable/EqualRowAndColumnPairs.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/EqualRowAndColumnPairs.kt)
> **Pattern:** sequence-vector keys · **Core page**

## The Problem

Given an $n \times n$ integer matrix `grid`, return the number of index pairs $(r, c)$ such that row $r$ and column $c$ are equal as ordered sequences of length $n$. Two sequences are equal if and only if they contain identical integers in the exact same order.

- Constraints: $1 \le n \le 200$; $1 \le \text{grid}[i][j] \le 10^5$.

## Examples

```
Example 1
Input:  grid = [[3, 2, 1],
                [1, 7, 6],
                [2, 7, 7]]
Output: 1
Explanation:
  Rows:    row 0 = [3, 2, 1], row 1 = [1, 7, 6], row 2 = [2, 7, 7].
  Columns: col 0 = [3, 1, 2], col 1 = [2, 7, 7], col 2 = [1, 6, 7].
  Exactly 1 pair matches: (row 2, col 1) = [2, 7, 7].

Example 2
Input:  grid = [[3, 1, 2, 2],
                [1, 4, 4, 5],
                [2, 4, 2, 2],
                [2, 4, 2, 2]]
Output: 3
Explanation:
  Row 0 = [3, 1, 2, 2] matches col 0 = [3, 1, 2, 2] -> pair (0, 0).
  Row 2 = [2, 4, 2, 2] matches col 2 = [2, 4, 2, 2] -> pair (2, 2).
  Row 3 = [2, 4, 2, 2] matches col 2 = [2, 4, 2, 2] -> pair (3, 2).
  No other (row, column) pair agrees element by element, giving 3 pairs total.
```

<figure>
<img src="../figures/ch10_equal_row_and_column_pairs.svg" alt="Equal Row And Column Pairs diagram"/>
</figure>

## Intuition: Row Sequences as Hash Map Keys

Consider `grid = [[3,1,2,2], [1,4,4,5], [2,4,2,2], [2,4,2,2]]`. Notice that rows `2` and `3` are both `[2, 4, 2, 2]`. Recording each row's multiplicity once in a hash map stores `[2, 4, 2, 2] -> 2`. When a second pass reads column `2` vertically as `[2, 4, 2, 2]`, a single map lookup returns `2` and counts both matching pairs `(2, 2)` and `(3, 2)` at once without comparing column `2` against every row individually.

Comparing every row directly against every column element by element incurs $\Theta(n^3)$ time: there are $n^2$ candidate index pairs $(r, c)$, and verifying equality for each pair scans up to $n$ coordinates. This cubic baseline wastes work because each row vector and each column vector is re-read $n$ times across independent pair checks, discarding the fact that identical rows contribute identically to any matching column.

Each row of the matrix is an ordered sequence of $n$ integers that can serve directly as a composite key in a frequency map, following the key-design principles introduced in [10.12](rank-transform-of-an-array.md) and [10.17](group-shifted-strings.md). Let $R_r \in \mathbb{Z}^n$ denote row $r$, let $C_c \in \mathbb{Z}^n$ denote column $c$, and for any length-$n$ integer sequence $v \in \mathbb{Z}^n$, define the row multiplicity function $\text{freq}(v) = |\{r \in [0, n) : R_r = v\}|$ counting how many rows equal $v$. Summing over all $n$ columns establishes the counting identity:

$$
|\{(r, c) : R_r = C_c\}| = \sum_{c=0}^{n-1} \text{freq}(C_c).
$$

In the algorithm, this identity splits the work into two $O(n^2)$ passes: Pass 1 inserts all $n$ row sequences into `rowCount`, and Pass 2 extracts each column sequence $C_c$ and adds `rowCount[C_c]` to the running total.

<div class="callout keyidea">
<span class="label">Key idea</span>

Indexing all $n$ row vectors into a frequency hash map $M : \mathbb{Z}^n \to \mathbb{Z}_{\ge 0}$ decouples row multiplicity from column traversal. Each of the $n$ rows and $n$ columns is hashed once in $O(n)$ time, collapsing the $O(n^3)$ Cartesian comparison into $O(n^2)$ expected time.

</div>

<div class="callout warn">
<span class="label">Key-type and serialization trap</span>

Using primitive arrays (`IntArray` in Kotlin or `int[]` in Java) directly as hash map keys fails without raising an exception because JVM arrays inherit reference-identity `equals` and `hashCode` from `Object`, causing structurally identical sequences to miss on lookup. Likewise, concatenating integers into a string without delimiters causes collisions such as `[11, 1]` and `[1, 11]` both mapping to `"111"`. Keys must use value-equality sequence containers (`List<Int>`, `tuple`, `Vec<i32>`) or explicitly delimited encodings.

</div>

```kotlin
val rowCount = mutableMapOf<List<Int>, Int>()
for (row in grid) rowCount[row.toList()] = rowCount.getOrDefault(row.toList(), 0) + 1

var count = 0
for (c in 0 until n) {
    val column = List(n) { grid[it][c] }
    count += rowCount[column] ?: 0
}
return count
```

Selecting `List<Int>` as the map key type relies on structural equality and content-based hashing. Two `List<Int>` instances such as `[3, 2, 1]` produce identical hash codes and compare equal whenever their elements agree position by position. This mirrors the canonical frequency-list key pattern in [9.2](../ch09-strings/group-anagrams.md), applied here to raw integer rows without string serialization or delimiter escaping.

The table below traces both passes on `grid = [[3,1,2,2],[1,4,4,5],[2,4,2,2],[2,4,2,2]]`:

| Phase | Index | Extracted sequence | Map update / lookup | Running `count` |
|---|---|---|---|---|
| Index rows | `r = 0` | `[3, 1, 2, 2]` | `rowCount[[3,1,2,2]] = 1` | `0` |
| Index rows | `r = 1` | `[1, 4, 4, 5]` | `rowCount[[1,4,4,5]] = 1` | `0` |
| Index rows | `r = 2` | `[2, 4, 2, 2]` | `rowCount[[2,4,2,2]] = 1` | `0` |
| Index rows | `r = 3` | `[2, 4, 2, 2]` | `rowCount[[2,4,2,2]] = 2` | `0` |
| Query cols | `c = 0` | `[3, 1, 2, 2]` | Lookup returns `1` | `1` |
| Query cols | `c = 1` | `[1, 4, 4, 4]` | Lookup returns `0` | `1` |
| Query cols | `c = 2` | `[2, 4, 2, 2]` | Lookup returns `2` | `3` |
| Query cols | `c = 3` | `[2, 5, 2, 2]` | Lookup returns `0` | `3` |

## Approach 1: Brute-Force Triple Loop ($O(n^3)$)

A direct baseline iterates over all $n$ rows and all $n$ columns, scanning all $n$ positions for each $(r, c)$ pair to verify element-wise equality. Although this requires $O(1)$ auxiliary space and is straightforward to implement, the three nested loops incur $O(n^3)$ time complexity, performing redundant element comparisons whenever rows or columns share prefixes or repeat identically.

## Approach 2: Row-Vector Frequency Map (Optimal)

```kotlin
class EqualRowAndColumnPairs {
    /**
     * @param grid n x n grid
     * @return     count of equal row/column pairs
     */
    fun equalPairs(grid: Array<IntArray>): Int {
        val n = grid.size
        val rowCount = mutableMapOf<List<Int>, Int>()

        for (row in grid) {
            val key = row.toList()
            rowCount[key] = rowCount.getOrDefault(key, 0) + 1
        }

        var count = 0
        for (c in 0 until n) {
            val column = List(n) { grid[it][c] }
            count += rowCount[column] ?: 0
        }
        return count
    }
}
```

```java
import java.util.*;

public class EqualRowAndColumnPairs {
    /**
     * @param grid n x n grid
     * @return     count of equal row/column pairs
     */
    public int equalPairs(int[][] grid) {
        int n = grid.length;
        Map<List<Integer>, Integer> rows = new HashMap<>();

        for (int[] row : grid) {
            List<Integer> key = new ArrayList<>();

            for (int v : row) key.add(v);
            rows.put(key, rows.getOrDefault(key, 0) + 1);
        }

        int count = 0;

        for (int c = 0; c < n; c++) {
            List<Integer> col = new ArrayList<>();

            for (int r = 0; r < n; r++) col.add(grid[r][c]);
            count += rows.getOrDefault(col, 0);
        }

        return count;
    }
}
```

```cpp
#include <vector>
#include <map>

class EqualRowAndColumnPairs {
public:
    /**
     * @param grid n x n grid
     * @return     count of equal row/column pairs
     */
    int equalPairs(std::vector<std::vector<int>>& grid) {
        int n = grid.size();
        std::map<std::vector<int>, int> rows;

        for (auto& row : grid) rows[row]++;

        int count = 0;

        for (int c = 0; c < n; c++) {
            std::vector<int> col;

            for (int r = 0; r < n; r++) col.push_back(grid[r][c]);
            count += rows[col];
        }

        return count;
    }
};
```

```python
def equal_pairs(grid: list[list[int]]) -> int:
    """
    @param grid: n x n grid
    @return:     count of equal row/column pairs
    """
    rows = {}

    for row in grid:
        rows[tuple(row)] = rows.get(tuple(row), 0) + 1

    count = 0

    for c in range(len(grid)):
        col = tuple(grid[r][c] for r in range(len(grid)))
        count += rows.get(col, 0)

    return count
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param grid n x n grid
    /// @return     count of equal row/column pairs
    pub fn equal_pairs(grid: Vec<Vec<i32>>) -> i32 {
        let n = grid.len();
        let mut rows: HashMap<Vec<i32>, i32> = HashMap::new();

        for row in &grid {
            *rows.entry(row.clone()).or_insert(0) += 1;
        }

        let mut count = 0;

        for c in 0..n {
            let col: Vec<i32> = (0..n).map(|r| grid[r][c]).collect();
            count += rows.get(&col).map_or(0, |&v| v);
        }

        count
    }
}
```

## Dry Run

**Input:** `grid = [[3,1,2,2],[1,4,4,5],[2,4,2,2],[2,4,2,2]]`.

```
rows: [3,1,2,2]:1, [1,4,4,5]:1, [2,4,2,2]:2
columns: [3,1,2,2] -> 1.  [1,4,4,4] -> 0.  [2,4,2,2] -> 2.  [2,5,2,2] -> 0.

count = 1 + 0 + 2 + 0 = 3 ✓
```

The row sequence `[2, 4, 2, 2]` occurs at both row 2 and row 3, so the frequency map records a multiplicity of 2 for that key. When column 2 (`[2, 4, 2, 2]`) is queried, the lookup contributes 2 to the running total, accounting for both `(2, 2)` and `(3, 2)` in a single table lookup, which combines with the match for `(0, 0)` to yield 3. Because the `List` key defines structural equality directly over its integer elements, no custom string encoding or delimiter scheme is required.

## Complexity

**Time.** Constructing and hashing $n$ row sequences of length $n$ takes $O(n^2)$ expected time, and constructing and querying $n$ column sequences of length $n$ also takes $O(n^2)$ expected time (note that the C++ implementation uses `std::map`, which incurs an additional $\log n$ comparison factor for $O(n^2 \log n)$ worst-case time):

$$
T(n) = O(n^2)
$$

**Space.** Storing up to $n$ distinct row sequences of length $n$ in the hash table requires quadratic space:

$$
S(n) = O(n^2)
$$

## Variants and Follow-Ups

**Group Anagrams** ([9.2](../ch09-strings/group-anagrams.md)) uses the same sequence-key grouping mechanism to partition inputs by canonical vector representation.

**Key-type safety (interview follow-up).** An interviewer may ask why `List<Int>` (or `tuple` in Python, `Vec<i32>` in Rust) is a valid hash-map key whereas `IntArray` (or `int[]` in Java) is defective. In Kotlin and Java, `List` implementations override `equals` and `hashCode` to inspect element contents structurally, whereas primitive arrays inherit reference-identity semantics from `Object`. Using `IntArray` directly as a key causes two distinct array instances with identical elements to hash to different buckets and compare unequal, causing every column lookup to miss without raising a runtime error.
