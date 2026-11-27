# 3.16 Shuffle An Array

> **Source:** [`src/main/kotlin/google/ShuffleWithRandomness.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/google/ShuffleWithRandomness.kt) (and `SongShuffle.kt`, the playlist variant)
> **Pattern:** Fisher–Yates in place · **Core page**

## The Problem

Design a data structure initialized with an integer array `nums` supporting two operations: `reset()`, which returns a copy of the original array, and `shuffle()`, which returns a uniformly random permutation of `nums`.

- Constraints: every one of the $n!$ permutations must occur with equal probability $1 / n!$; each operation should execute in $O(n)$ time.

## Examples

```
Example 1
Input:  operations = ["Solution", "shuffle", "reset", "shuffle"]
        arguments  = [[[1, 2, 3]], [], [], []]
Output: [null, [3, 1, 2], [1, 2, 3], [1, 3, 2]]
Explanation: Solution([1, 2, 3]) stores the original array. The first shuffle() returns
  one of the 3! = 6 permutations uniformly at random (for instance, [3, 1, 2]).
  reset() restores [1, 2, 3]. The second shuffle() draws a fresh uniform permutation
  (for instance, [1, 3, 2]).

Example 2
Input:  operations = ["Solution", "shuffle", "reset"]
        arguments  = [[[7]], [], []]
Output: [null, [7], [7]]
Explanation: With n = 1, only 1! = 1 permutation exists, so both shuffle() and reset()
  return [7].
```

<figure>
<img src="../figures/ch03_shuffle_an_array.svg" alt="Shuffle An Array diagram"/>
</figure>

## Intuition: Fisher–Yates In-Place Sampling

Picture dealing `nums = [1, 2, 3]` from right to left to fill three output slots. For the last slot (index `2`), all 3 elements `[1, 2, 3]` remain in the unfixed pool, so one candidate is chosen uniformly at random (probability $1/3$) and swapped into index `2`. Suppose `1` is drawn and swapped with `3`, leaving `[3, 2]` unfixed and `[1]` locked at the end. For index `1`, only the 2 remaining candidates `[3, 2]` are eligible (probability $1/2$ each); once index `1` is filled, the lone remaining element stays at index `0` with probability $1$. Every one of the $3! = 6$ permutations arises from one unique sequence of draws with probability $(1/3) \cdot (1/2) \cdot 1 = 1/6$.

For a general array of length $n$, two common baselines fail either the runtime target or the uniformity requirement. Assigning each element a random key and sorting by key produces a uniform permutation (barring key collisions), but requires $O(n \log n)$ time and extra memory for key-element pairs. Conversely, looping index `i` from `0` to `n - 1` and swapping `nums[i]` with a random index `j` drawn from the entire array `[0, n - 1]` runs in $O(n)$ time, yet is mathematically biased: it generates $n^n$ equally likely random choice sequences mapped onto $n!$ permutations. For every $n \ge 3$, $n!$ does not divide $n^n$ (for example, $3^3 = 27$ is not divisible by $3! = 6$), so by the pigeonhole principle some permutations must receive strictly higher probability than others.

The Fisher–Yates (Knuth) shuffle achieves exact $1 / n!$ uniformity in $O(n)$ time by shrinking the sampling pool as each position is finalized. Iterating the boundary index `i` downward from `n - 1` to `1`, the algorithm partitions the array into an unfixed prefix `nums[0..i]` of $i + 1$ remaining candidates and a finalized suffix `nums[i+1..n-1]`. It draws candidate index `j` uniformly at random from the closed interval `[0, i]` and swaps `nums[i]` with `nums[j]`, locking the chosen element into position `i`:

```kotlin
val rand = Random()
for (i in lastIndex downTo 1) {
    val j = rand.nextInt(i + 1)      // uniform in [0, i]
    nums[i] = nums[j].also { nums[j] = nums[i] }
}
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Drawing <code>j</code> uniformly from the shrinking prefix <code>[0, i]</code> produces $n \cdot (n - 1) \cdots 2 \cdot 1 = n!$ equiprobable decision paths in one-to-one correspondence with the $n!$ permutations, guaranteeing that every permutation occurs with exact probability $1 / n!$.

</div>

**Inductive uniformity invariant.** Before step `i`, each of the $k = i + 1$ elements residing in `nums[0..i]` has been selected for none of the finalized suffix positions `i + 1..n - 1`. Choosing `j` uniformly from `[0, i]` places each remaining element into slot `i` with conditional probability $1 / k = 1 / (i + 1)$. Multiplying these conditional probabilities across all remaining pool sizes $k$ from $n$ down to $1$ assigns every complete permutation probability $\prod_{k=1}^{n} \frac{1}{k} = \frac{1}{n!}$. Mechanically, each decrement of `i` shrinks the random draw range `[0, i]` by one slot and freezes `nums[i]` in the finalized suffix so that no later swap can disturb it.

**Extension to constrained playlist shuffling.** In the repository, `ShuffleWithRandomness.kt` extends this engine to the constrained playlist problem ("shuffle songs so that no artist repeats within a cooldown window"). Individual per-artist queues are shuffled via Fisher–Yates, and a higher-level scheduler samples uniformly from the pool of currently eligible artists whose cooldown has elapsed. Fisher–Yates supplies the uniform randomization primitive, while the eligible-artist pool enforces the domain constraint.

<div class="callout warn">
<span class="label">Boundary Condition</span>

The random index <code>j</code> must include <code>i</code> itself (<code>rand.nextInt(i + 1)</code>, not <code>rand.nextInt(i)</code>). Excluding <code>i</code> forces every element to move out of its current slot, restricting the output to derangements and eliminating valid permutations where an element stays fixed. Furthermore, <code>reset()</code> and <code>shuffle()</code> must clone <code>original</code> so that caller mutations to a returned array never corrupt stored state.

</div>

Tracing one random execution on `nums = [1, 2, 3]` illustrates how the unfixed prefix contracts at each step:

| Step (`i`) | Sampling Pool `[0..i]` | Pool Size | Drawn `j` | Swap | Array After Step | Finalized Suffix |
| :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| init | `[0, 1, 2]` | `3` | - | none | `[1, 2, 3]` | `[]` |
| `2` | `[0, 1, 2]` | `3` | `0` | `a[2] <-> a[0]` | `[3, 2, 1]` | `[1]` |
| `1` | `[0, 1]` | `2` | `1` | `a[1] <-> a[1]` | `[3, 2, 1]` | `[2, 1]` |

With `i = 0` fixed automatically as the sole remaining element (`3`), the trajectory produces `[3, 2, 1]` with probability $(1/3) \cdot (1/2) \cdot 1 = 1/6$.

## Approach 1: Random-Key Sorting ($O(n \log n)$)

Assigning each element an independent random priority key and sorting by key yields a uniform permutation (assuming continuous or collision-free keys), but incurs an $O(n \log n)$ time cost and extra memory for key pairs.

## Approach 2: Fisher–Yates In-Place Shuffle (Reference Implementation, Optimal)

```kotlin
import java.util.Random

class Solution(private val original: IntArray) {
    private val rand = Random()

    /**
     * @return the original array
     */
    fun reset(): IntArray = original.clone()

    /**
     * @return a uniformly random permutation
     */
    fun shuffle(): IntArray {
        val nums = original.clone()

        for (i in nums.lastIndex downTo 1) {
            val j = rand.nextInt(i + 1)        // uniform in [0, i]
            nums[i] = nums[j].also { nums[j] = nums[i] }
        }
        return nums
    }
}
```

```java
import java.util.*;

public class Solution {
    private final int[] original;
    private final Random rand = new Random();

    public Solution(int[] nums) { original = nums.clone(); }

    /**
     * @return the original array
     */
    public int[] reset() { return original.clone(); }

    /**
     * @return a uniformly random permutation
     */
    public int[] shuffle() {
        int[] a = original.clone();

        for (int i = a.length - 1; i > 0; i--) {
            int j = rand.nextInt(i + 1);       // uniform in [0, i]
            int t = a[i]; a[i] = a[j]; a[j] = t;
        }

        return a;
    }
}
```

```cpp
#include <vector>
#include <random>

class Solution {
    std::vector<int> original;
    std::mt19937 rng;

public:
    Solution(std::vector<int>& nums) : original(nums), rng(std::random_device{}()) {}

    /**
     * @return the original array
     */
    std::vector<int> reset() { return original; }

    /**
     * @return a uniformly random permutation
     */
    std::vector<int> shuffle() {
        std::vector<int> a = original;

        for (int i = (int)a.size() - 1; i > 0; i--) {
            std::uniform_int_distribution<int> dist(0, i);
            int j = dist(rng);                 // uniform in [0, i]
            std::swap(a[i], a[j]);
        }

        return a;
    }
};
```

```python
import random

class Solution:
    """@param nums: the array to shuffle and reset"""

    def __init__(self, nums: list[int]):
        self.original = nums[:]

    def reset(self) -> list[int]:
        return self.original[:]

    def shuffle(self) -> list[int]:
        a = self.original[:]

        for i in range(len(a) - 1, 0, -1):
            j = random.randint(0, i)        # uniform in [0, i]
            a[i], a[j] = a[j], a[i]

        return a
```

```rust
use rand::Rng;

struct Solution {
    original: Vec<i32>,
}

impl Solution {
    fn new(nums: Vec<i32>) -> Self { Self { original: nums } }

    /// @return the original array
    fn reset(&self) -> Vec<i32> { self.original.clone() }

    /// @return a uniformly random permutation
    fn shuffle(&self) -> Vec<i32> {
        let mut a = self.original.clone();
        let mut rng = rand::thread_rng();

        for i in (1..a.len()).rev() {
            let j = rng.gen_range(0..=i);   // uniform in [0, i]
            a.swap(i, j);
        }

        a
    }
}
```

## Dry Run

**Input:** `nums = [1,2,3]`. One possible shuffle trajectory:

```
i=2: j = random in [0,2].  say j=0.  swap a[2]↔a[0] -> [3,2,1]
i=1: j = random in [0,1].  say j=1.  swap a[1]↔a[1] -> [3,2,1]  (no-op)
Output: [3,2,1]
```

**Uniformity verification.** For `nums = [1, 2, 3]`, there are $3! = 6$ distinct permutations. At `i = 2`, the algorithm chooses among 3 candidates with probability $1/3$; at `i = 1`, it chooses among 2 remaining candidates with probability $1/2$; and at `i = 0`, 1 element remains with probability $1$. Multiplying these independent probabilities gives $(1/3) \cdot (1/2) \cdot 1 = 1/6$ for every leaf in the decision tree. Invoking `reset()` returns a fresh clone of `[1, 2, 3]` unaffected by prior shuffles.

## Complexity

**Time.** Both `reset()` and `shuffle()` copy $n$ elements, and `shuffle()` performs $n - 1$ constant-time random draws and swaps:

$$
T(n) = O(n)
$$

**Space.** Storing the immutable `original` array and returning a cloned working array requires linear space:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **ShuffleWithRandomness.kt and SongShuffle.kt** (repository): generalize Fisher–Yates to playlist shuffling with artist-diversity constraints by combining per-artist bucket shuffles with a cooldown-gated eligible pool.
- **K Closest Points To Origin** ([14.3](../ch14-sorting/k-closest-points-to-origin.md)): applies uniform random index selection in a different algorithmic setting (randomized Quickselect pivot choice).
- **Interview follow-up:** "Why is selecting `j` from `[0, i]` rather than `[0, n)` essential?" Selecting from `[0, n)` at each step yields $n^n$ execution sequences mapped onto $n!$ permutations. Since $n!$ does not divide $n^n$ for $n \ge 3$, the resulting distribution is provably non-uniform. Shrinking the sampling interval to `[0, i]` via `rand.nextInt(i + 1)` establishes a bijection between the $n!$ random choice tuples and the $n!$ permutations, guaranteeing exact uniformity.
