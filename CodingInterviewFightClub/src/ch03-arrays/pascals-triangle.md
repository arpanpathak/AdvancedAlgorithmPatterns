# 3.19 Pascal's Triangle

> **Source:** [`src/main/kotlin/math/dp/PascalsTriangle.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/math/dp/PascalsTriangle.kt)
> **Pattern:** row-by-row recurrence · **Core page**

## The Problem

Given a positive integer `numRows`, generate and return the first `numRows` rows of Pascal's triangle as a list of integer lists. Row $r$ (0-indexed, for $0 \le r < \text{numRows}$) has length $r + 1$, begins and ends with `1`, and sets every interior entry `row[j]` ($0 < j < r$) to the sum of the two entries directly above it in row $r - 1$: `prevRow[j - 1] + prevRow[j]`.

- Constraints: $1 \le \text{numRows} \le 30$.

## Examples

```
Example 1
Input:  numRows = 5
Output: [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]
Explanation: Each row starts and ends with 1, and interior entries sum adjacent elements above:
  Row 0: [1]
  Row 1: [1, 1]
  Row 2: [1, 1 + 1, 1] = [1, 2, 1]
  Row 3: [1, 1 + 2, 2 + 1, 1] = [1, 3, 3, 1]
  Row 4: [1, 1 + 3, 3 + 3, 3 + 1, 1] = [1, 4, 6, 4, 1].

Example 2
Input:  numRows = 1
Output: [[1]]
Explanation: Only row 0 is generated, containing the single boundary entry [1].
```

<figure>
<img src="../figures/ch03_pascals_triangle.svg" alt="Pascal's Triangle diagram"/>
</figure>

## Intuition: Pre-Filling Edges and Computing Interior Entries

Consider `numRows = 5`. Picture building the triangle one row at a time from top to bottom, starting with `[1]` at row `0` and `[1, 1]` at row `1`. Every row starts and ends with `1`, so pre-filling row `2` as `[1, 1, 1]` leaves only the single interior slot to compute from the two entries directly above it (`1 + 1 = 2`), giving `[1, 2, 1]`. Applying the same two-parent sum produces row `3` (`[1, 3, 3, 1]`) via `1 + 2 = 3` and `2 + 1 = 3`, and row `4` (`[1, 4, 6, 4, 1]`) via `1 + 3 = 4`, `3 + 3 = 6`, and `3 + 1 = 4`.

Formally, let $n = \text{numRows}$ be the number of rows. Each entry at $0$-based row $i$ and column $j$ ($0 \le j \le i$) equals the binomial coefficient $\binom{i}{j}$. A baseline approach that evaluates each entry independently from the factorial formula $\frac{i!}{j!(i - j)!}$ performs $O(i)$ multiplications per entry (leading to $O(n^3)$ total work) and overflows 64-bit integers as early as $i = 21$, well below the constraint $\text{numRows} \le 30$.

Pascal's identity eliminates both redundant work and factorial overflow by expressing each interior entry at row $i$ and column $j$ as the sum of the two entries directly above it in row $i - 1$:

$$
\binom{i}{j} = \binom{i - 1}{j - 1} + \binom{i - 1}{j}, \qquad 1 \le j \le i - 1,
$$

In the algorithm, this recurrence fills each interior cell `result[i][j]` by reading the two adjacent cells `result[i - 1][j - 1]` and `result[i - 1][j]` from the already-completed previous row in $O(1)$ time. Its boundary values are $\binom{i}{0} = \binom{i}{i} = 1$ for every row $i \ge 0$. Because every row $i$ contains $i + 1$ entries whose first and last elements are `1`, pre-filling each row with `1` establishes both boundaries upfront. Rows `0` (`[1]`) and `1` (`[1, 1]`) have no interior indices at all and are already complete upon initialization. Starting at `i = 2`, the inner loop iterates strictly over the interior indices `1 until i`, where both `j - 1 >= 0` and `j <= i - 1` are guaranteed to be valid indices in `result[i - 1]`.

<div class="callout keyidea">
<span class="label">Key idea</span>

Pre-initializing row <code>i</code> to <code>i + 1</code> ones fixes both boundary columns (<code>j = 0</code> and <code>j = i</code>) in advance, making the inner recurrence <code>result[i][j] = result[i - 1][j - 1] + result[i - 1][j]</code> branch-free over the interior range <code>1 &lt;= j &lt;= i - 1</code>.

</div>

<div class="callout warn">
<span class="label">Boundary Condition</span>

When <code>numRows</code> is <code>1</code> or <code>2</code>, the outer loop range <code>2 until numRows</code> is empty and returns <code>[[1]]</code> or <code>[[1], [1, 1]]</code> without indexing <code>result[i - 1]</code>. At the upper constraint <code>numRows = 30</code>, the largest entry is $\binom{29}{14} = 77{,}558{,}760$, which fits comfortably inside a 32-bit signed integer (maximum $2{,}147{,}483{,}647$) without overflow.

</div>

The table below traces the row-by-row construction for `numRows = 5`:

| Row `i` | Pre-filled Row | Interior Updates `(j: parent sum)` | Final Row `result[i]` |
| :---: | :--- | :--- | :--- |
| `0` | `[1]` | none | `[1]` |
| `1` | `[1, 1]` | none | `[1, 1]` |
| `2` | `[1, 1, 1]` | `j=1: 1 + 1 = 2` | `[1, 2, 1]` |
| `3` | `[1, 1, 1, 1]` | `j=1: 1 + 2 = 3`, `j=2: 2 + 1 = 3` | `[1, 3, 3, 1]` |
| `4` | `[1, 1, 1, 1, 1]` | `j=1: 1 + 3 = 4`, `j=2: 3 + 3 = 6`, `j=3: 3 + 1 = 4` | `[1, 4, 6, 4, 1]` |

Pre-filling every row with `1` yields a compact nested loop over interior coordinates:

```kotlin
val result = MutableList(numRows) { MutableList(it + 1) { 1 } }

for (i in 2 until numRows) {
    for (j in 1 until i) {
        result[i][j] = result[i - 1][j - 1] + result[i - 1][j]
    }
}
return result
```

**Why pre-fill with 1s:** Both boundary columns of the triangle are always `1`. Initializing each row with `1` eliminates boundary conditionals inside the inner loop.

**Why the inner loop runs over `1 until i`:** Row `i` has `i + 1` entries indexed from `0` to `i`. Indices `0` and `i` are boundary entries already initialized to `1`, so the interior spans `1` through `i - 1`, ensuring that both `j - 1` and `j` remain valid indices in row `i - 1`.

## Approach 1: Incremental Boundary Insertion

Appending a leading `1`, computing interior sums from the previous row, and appending a trailing `1` achieves the same asymptotic complexity with slightly more index management.

## Approach 2: Pre-Fill and Compute Interior (Optimal)

```kotlin
class PascalsTriangle {
    /**
     * @param numRows number of rows
     * @return        Pascal's triangle rows
     */
    fun generate(numRows: Int): List<List<Int>> {
        val result = MutableList(numRows) { MutableList(it + 1) { 1 } }

        for (i in 2 until numRows) {
            for (j in 1 until i) {
                result[i][j] = result[i - 1][j - 1] + result[i - 1][j]
            }
        }
        return result
    }
}
```

```java
import java.util.*;

public class PascalsTriangle {
    /**
     * @param numRows number of rows
     * @return        Pascal's triangle rows
     */
    public List<List<Integer>> generate(int numRows) {
        List<List<Integer>> result = new ArrayList<>();

        for (int i = 0; i < numRows; i++) {
            List<Integer> row = new ArrayList<>(Collections.nCopies(i + 1, 1));

            for (int j = 1; j < i; j++) {
                row.set(j, result.get(i - 1).get(j - 1) + result.get(i - 1).get(j));
            }
            result.add(row);
        }

        return result;
    }
}
```

```cpp
#include <vector>

class PascalsTriangle {
public:
    /**
     * @param numRows number of rows
     * @return        Pascal's triangle rows
     */
    std::vector<std::vector<int>> generate(int numRows) {
        std::vector<std::vector<int>> result;

        for (int i = 0; i < numRows; i++) {
            std::vector<int> row(i + 1, 1);            // edges are 1

            for (int j = 1; j < i; j++) {
                row[j] = result[i - 1][j - 1] + result[i - 1][j];
            }
            result.push_back(row);
        }

        return result;
    }
};
```

```python
def generate(num_rows: int) -> list[list[int]]:
    """
    @param num_rows: number of rows
    @return:         Pascal's triangle rows
    """
    result = [[1] * (i + 1) for i in range(num_rows)]   # edges are 1

    for i in range(2, num_rows):
        for j in range(1, i):
            result[i][j] = result[i - 1][j - 1] + result[i - 1][j]

    return result
```

```rust
impl Solution {
    /// @param num_rows number of rows
    /// @return         Pascal's triangle rows
    pub fn generate(num_rows: i32) -> Vec<Vec<i32>> {
        let n = num_rows as usize;
        let mut result: Vec<Vec<i32>> = Vec::with_capacity(n);

        for i in 0..n {
            let mut row = vec![1; i + 1];

            for j in 1..i {
                row[j] = result[i - 1][j - 1] + result[i - 1][j];
            }
            result.push(row);
        }

        result
    }
}
```

## Dry Run

**Input:** `numRows = 5`.

```
result = [[1], [1,1], [1,1,1], [1,1,1,1], [1,1,1,1,1]]   (pre-filled)

i=2: j=1: result[2][1] = result[1][0] + result[1][1] = 1+1 = 2.  row: [1,2,1]
i=3: j=1: result[3][1] = 1+1 = 2.  j=2: result[3][2] = result[2][1]+result[2][2] = 2+1 = 3.  row: [1,3,3,1]
i=4: j=1: 2.  j=2: 3+3=6.  j=3: 3+1=4.  row: [1,4,6,4,1]

Output: [[1],[1,1],[1,2,1],[1,3,3,1],[1,4,6,4,1]] ✓
```

Pre-filling handles all boundary entries, leaving only six interior entries to be computed across all five rows. The recurrence `row[i][j] = row[i - 1][j - 1] + row[i - 1][j]` directly mirrors the tabular dynamic programming formulation in [Section 2.0](../ch02-dynamic-programming/pattern-primer.md).

## Complexity

**Time.** Letting $n = \text{numRows}$ be the number of rows, the triangle contains $\frac{n(n + 1)}{2}$ entries, each computed in $O(1)$ time:

$$
T(n) = O(n^2)
$$

Each interior cell performs one addition of two previously stored values from the row directly above it.

**Space.** Storing the full triangle requires quadratic space:

$$
S(n) = O(n^2)
$$

Row $i$ allocates $i + 1$ integers, summing to $\frac{n(n + 1)}{2}$ stored entries across all $n$ rows.

## Variants and Follow-Ups

- **Pascal's Triangle II** (`math/dp/PascalsTriangle_II.kt`): Returns a single row by updating one $O(n)$ array in place from right to left.
- **Interview follow-up:** "Why pre-fill each row with 1s instead of inserting boundary elements inside the loop?" Because every boundary entry equals `1`, pre-filling makes the inner loop branch-free. The loop bounds `1 until i` correspond directly to the interior indices where both parent entries exist.
