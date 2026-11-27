# 16.5 Maximum XOR Of Two Numbers

> **Source:** [`src/main/kotlin/bitset/MaximumXorOfTwoNumsInArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/bitset/MaximumXorOfTwoNumsInArray.kt)
> **Pattern:** binary trie · **Core page**

## The Problem

Given a non-empty integer array `nums` of length $n$, return the **maximum bitwise XOR** `nums[i] ^ nums[j]` over all index pairs $(i, j)$ satisfying $0 \le i \le j < n$. Choosing the same index ($i = j$) is allowed and evaluates to `0` (which determines the answer when $n = 1$). At each bit position $k$, bitwise XOR produces `1` if and only if the two operands differ at bit $k$.

- Constraints: $1 \le n \le 2 \times 10^5$; $0 \le \text{nums}[i] \le 2^{31} - 1$.

## Examples

**Example 1:**
- `Input:` `nums = [3, 10, 5, 25, 2, 8]`
- `Output:` `28`
- `Explanation:` Writing `5` and `25` in 5-bit binary gives `5 = 00101_2` and `25 = 11001_2`. Their bitwise XOR is `00101_2 ^ 11001_2 = 11100_2 = 16 + 8 + 4 = 28`. Every other pair yields a smaller value (for example, `3 ^ 25 = 00011_2 ^ 11001_2 = 11010_2 = 26` and `10 ^ 25 = 01010_2 ^ 11001_2 = 10011_2 = 19`), so `28` is the global maximum.

**Example 2:**
- `Input:` `nums = [14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]`
- `Output:` `127`
- `Explanation:` The largest element in `nums` is `92`, which fits in 7 bits, so no pairwise XOR can exceed `1111111_2 = 127`. Pairing `36 = 0100100_2` with `91 = 1011011_2` produces opposite bits at all seven low positions: `0100100_2 ^ 1011011_2 = 1111111_2 = 127`, achieving the theoretical upper bound.

<figure>
<img src="../figures/ch16_maximum_xor_of_two_numbers.svg" alt="Maximum XOR Of Two Numbers diagram"/>
</figure>

## Intuition: Greedy Per-Bit Maximization with a Binary Trie

Consider `nums = [3, 10, 5, 25, 2, 8]` in 5-bit binary (`00011`, `01010`, `00101`, `11001`, `00010`, `01000`) and suppose the query element is `5` (`00101`). Winning bit 4 alone adds `16` to the XOR, which strictly beats winning bits 3, 2, 1, and 0 combined (`8 + 4 + 2 + 1 = 15`). Because `5` has `0` at bit 4, any partner with `1` at bit 4 immediately outperforms every partner with `0` at bit 4, locking in `25` (`11001`) on the very first decision and yielding `5 ^ 25 = 11100_2 = 28`.

### Why the Baseline Fails

Evaluating `nums[i] ^ nums[j]` for every unordered pair $(i, j)$ requires $\binom{n}{2} = \Theta(n^2)$ operations. For $n = 2 \times 10^5$, this baseline performs roughly $2 \times 10^{10}$ XOR comparisons, exceeding time limits by two orders of magnitude.

### The Structural Invariant

Let $x$ and $y$ be any two 32-bit integers, let $i \in \{0, \dots, 31\}$ be a bit position, and let $j$ index all strictly lower bit positions ($0 \le j < i$). Bitwise XOR acts independently on each bit position: bit $i$ of $x \oplus y$ equals 1 if and only if $x$ and $y$ differ at bit $i$. Binary place values satisfy the strict dominance inequality:

$$
2^i > \sum_{j=0}^{i-1} 2^j = 2^i - 1
$$

In the algorithm, this inequality guarantees that descending from bit 31 down to bit 0 and moving the trie pointer to `children[curBit ^ 1]` whenever it exists is unconditionally optimal, pruning the entire same-bit subtree at level $i$ without ever needing to backtrack.

A **binary trie** (adapting the prefix tree from [Chapter 13](../ch13-tries/index.md) to the two-symbol alphabet $\{0, 1\}$) stores every element's 32-bit binary representation from MSB to LSB. During a query for `num`, checking whether any element shares the current prefix and has the opposite bit at level $i$ reduces from an $O(n)$ scan to a single $O(1)$ child lookup.

<div class="callout keyidea">
<span class="label">Key idea</span>

Because $2^i > 2^i - 1$, maximizing XOR is lexicographic from MSB to LSB. A binary trie indexes all $n$ integers by their bit prefixes so each query resolves all 32 greedy decisions in $O(32)$ pointer or arena-index hops, reducing total time from $O(n^2)$ to $O(32n)$.

</div>

<div class="callout warn">
<span class="label">Watch out</span>

All numbers inserted into the trie have the same fixed bit-width (32 bits), so every non-leaf node along a valid path has at least one child (the queried element itself is already in the trie). In languages where `>>` on signed integers performs sign extension, masking with `& 1` after shifting `(num >> i) & 1` isolates the exact bit at position $i$ without sign contamination.

</div>

### Intermediate State Progression (`nums = [3, 10, 5, 25, 2, 8]`, querying `num = 5 = 00101`)

| Bit Level (`i`) | Weight ($2^i$) | Bit of `5` | Preferred Bit (`bit ^ 1`) | Opposite Child Exists? | Chosen Path Prefix | Accumulated `curSum` |
|-----------------|----------------|------------|---------------------------|------------------------|--------------------|----------------------|
| 4 | 16 | `0` | `1` | Yes (partner `25`) | `1` | `16` |
| 3 | 8 | `0` | `1` | Yes (partner `25`) | `11` | `24` |
| 2 | 4 | `1` | `0` | Yes (partner `25`) | `110` | `28` |
| 1 | 2 | `0` | `1` | No (only `0` exists) | `1100` | `28` |
| 0 | 1 | `1` | `0` | No (only `1` exists) | `11001` (`25`) | `28` |

<figure>
<img src="../figures/ch16_maximum_xor_of_two_numbers_trace.svg" alt="Maximum XOR Of Two Numbers binary trie greedy query trace"/>
</figure>

## Approach 1: All Pairs ($O(n^2)$)

Evaluating `nums[i] xor nums[j]` over all pairs $i < j$ is correct, but quadratic time is infeasible for $n = 2 \times 10^5$.

## Approach 2: Binary Trie (Optimal)

```kotlin
class MaximumXorOfTwoNumsInArray {
    data class Trie(val children: Array<Trie?> = arrayOfNulls(2))   // bit 0, bit 1

    /**
     * @param nums input array
     * @return     maximum XOR of any two elements
     */
    fun findMaximumXOR(nums: IntArray): Int {
        val root = buildTrie(nums)

        var max = Int.MIN_VALUE
        for (num in nums) {
            var curNode = root
            var curSum = 0

            for (i in 31 downTo 0) {                 // MSB first
                val curBit = if ((1 shl i and num) != 0) 1 else 0

                // Prefer the opposite bit: it makes this XOR bit 1
                if (curNode.children[curBit xor 1] != null) {
                    curSum += (1 shl i)
                    curNode = curNode.children[curBit xor 1]!!
                } else {
                    curNode = curNode.children[curBit]!!
                }
            }
            max = maxOf(max, curSum)
        }
        return max
    }

    private fun buildTrie(nums: IntArray): Trie {
        val root = Trie()

        for (num in nums) {
            var ptr = root
            for (i in 31 downTo 0) {
                val currBit = if ((1 shl i and num) != 0) 1 else 0
                if (ptr.children[currBit] == null) {
                    ptr.children[currBit] = Trie()
                }
                ptr = ptr.children[currBit]!!
            }
        }
        return root
    }
}
```

```java
public class MaximumXorOfTwoNumbers {
    private static class Trie {
        Trie[] children = new Trie[2];               // bit 0, bit 1
    }

    /**
     * @param nums input array
     * @return     maximum XOR of any two elements
     */
    public int findMaximumXOR(int[] nums) {
        Trie root = new Trie();

        for (int num : nums) {                       // build: MSB first
            Trie node = root;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >>> i) & 1;
                if (node.children[bit] == null) node.children[bit] = new Trie();
                node = node.children[bit];
            }
        }

        int max = 0;

        for (int num : nums) {                       // query: prefer the opposite bit
            Trie node = root;
            int cur = 0;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >>> i) & 1;
                if (node.children[bit ^ 1] != null) {   // opposite exists: take it
                    cur |= (1 << i);
                    node = node.children[bit ^ 1];
                } else {
                    node = node.children[bit];
                }
            }
            max = Math.max(max, cur);
        }

        return max;
    }
}
```

```cpp
#include <vector>

class MaximumXorOfTwoNumbers {
    struct Trie {
        Trie* children[2] = {nullptr, nullptr};
    };

public:
    /**
     * @param nums input array
     * @return     maximum XOR of any two elements
     */
    int findMaximumXOR(std::vector<int>& nums) {
        Trie* root = new Trie();

        for (int num : nums) {                       // build: MSB first
            Trie* node = root;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >> i) & 1;
                if (!node->children[bit]) node->children[bit] = new Trie();
                node = node->children[bit];
            }
        }

        int max = 0;

        for (int num : nums) {                       // query: prefer the opposite bit
            Trie* node = root;
            int cur = 0;

            for (int i = 31; i >= 0; i--) {
                int bit = (num >> i) & 1;
                if (node->children[bit ^ 1]) {       // opposite exists: take it
                    cur |= (1 << i);
                    node = node->children[bit ^ 1];
                } else {
                    node = node->children[bit];
                }
            }
            max = std::max(max, cur);
        }

        return max;
    }
};
```

```python
class Trie:
    def __init__(self):
        self.children = [None, None]         # bit 0, bit 1

def find_maximum_xor(nums: list[int]) -> int:
    """
    @param nums: input array
    @return:     maximum XOR of any two elements
    """
    root = Trie()

    for num in nums:                         # build: MSB first
        node = root

        for i in range(31, -1, -1):
            bit = (num >> i) & 1
            if not node.children[bit]:
                node.children[bit] = Trie()
            node = node.children[bit]

    best = 0

    for num in nums:                         # query: prefer the opposite bit
        node = root
        cur = 0

        for i in range(31, -1, -1):
            bit = (num >> i) & 1
            if node.children[bit ^ 1]:       # opposite exists: take it
                cur |= 1 << i
                node = node.children[bit ^ 1]
            else:
                node = node.children[bit]
        best = max(best, cur)

    return best
```

```rust
// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

#[derive(Default)]
struct TrieNode {
    children: [Option<NodeIndex>; 2],        // bit 0, bit 1
}

pub fn find_maximum_xor(nums: &[i32]) -> i32 {
    let mut nodes = vec![TrieNode::default()];

    for &num in nums {                       // build: MSB first
        let mut curr: NodeIndex = 0;

        for i in (0..32).rev() {
            let bit = ((num >> i) & 1) as usize;
            curr = match nodes[curr].children[bit] {
                Some(next) => next,
                None => {
                    let next = nodes.len();
                    nodes.push(TrieNode::default());
                    nodes[curr].children[bit] = Some(next);
                    next
                }
            };
        }
    }

    let mut best = 0;

    for &num in nums {                       // query: prefer the opposite bit
        let mut curr: NodeIndex = 0;
        let mut cur_xor = 0;

        for i in (0..32).rev() {
            let bit = ((num >> i) & 1) as usize;
            if let Some(opp) = nodes[curr].children[bit ^ 1] {
                cur_xor |= 1 << i;
                curr = opp;
            } else if let Some(same) = nodes[curr].children[bit] {
                curr = same;
            }
        }
        best = best.max(cur_xor);
    }

    best
}
```

```rust
// LeetCode Rust Signature
impl Solution {
    /// @param nums input array
    /// @return     maximum XOR of any two elements
    pub fn find_maximum_xor(nums: Vec<i32>) -> i32 {
        let mut nodes: Vec<[Option<usize>; 2]> = vec![[None; 2]];

        for &num in &nums {                  // build: MSB first
            let mut curr = 0;

            for i in (0..32).rev() {
                let bit = ((num >> i) & 1) as usize;
                if let Some(next) = nodes[curr][bit] {
                    curr = next;
                } else {
                    let next = nodes.len();
                    nodes.push([None; 2]);
                    nodes[curr][bit] = Some(next);
                    curr = next;
                }
            }
        }

        let mut best = 0;

        for &num in &nums {                  // query: prefer the opposite bit
            let mut curr = 0;
            let mut cur_xor = 0;

            for i in (0..32).rev() {
                let bit = ((num >> i) & 1) as usize;
                if let Some(opp) = nodes[curr][bit ^ 1] {
                    cur_xor |= 1 << i;
                    curr = opp;
                } else if let Some(same) = nodes[curr][bit] {
                    curr = same;
                }
            }
            best = best.max(cur_xor);
        }

        best
    }
}
```

## Dry Run

**Input:** `nums = [3,10,5,25,2,8]` (trace truncated to 5 low bits).

```
trie paths: 3=00011, 10=01010, 5=00101, 25=11001, 2=00010, 8=01000

query num=5 (00101) -- the optimal partner is 25 (11001), XOR = 11100 = 28:
  bit4: 5 has 0 -> want 1: exists (25) -> cur += 16.  node on the {1,...} path
  bit3: 5 has 0 -> want 1: exists (25) -> cur += 8.   node on {11,...}
  bit2: 5 has 1 -> want 0: exists (25 has 0) -> cur += 4.  node on {110,...}
  bit1: 5 has 0 -> want 1: 25 has 0 -> absent -> take 0-child.  cur += 0.
  bit0: 5 has 1 -> want 0: 25 has 1 -> absent -> take 1-child.  cur += 0.
  cur = 28 ✓   (the max over all queries)
```

Because bit 4 contributes 16, which exceeds the maximum possible sum of bits 0 through 3 (15), selecting the opposite child at bit 4 whenever it exists is unconditionally optimal. The trie performs each opposite-child existence test in a single pointer lookup.

## Complexity

**Time.** One 32-bit traversal per element during construction and one during querying:

$$
T(n) = O(32n) = O(n)
$$

**Space.** The trie contains at most $32n$ nodes in the worst case:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Maximum XOR With An Element From Array (queries):** Uses the same binary trie augmented with a per-node minimum value to filter candidates by an upper bound per query.
- **Trie family:** [13.1](../ch13-tries/implement-trie.md) implements the same prefix tree over a 26-letter alphabet; here the alphabet is $\{0, 1\}$.
- **Interview follow-up:** "Why does per-bit greediness produce the global maximum?" Each bit's weight ($2^i$) strictly exceeds the sum of all lower bits combined ($2^i - 1$), so choosing a 1 at bit $i$ dominates any combination of lower bits. This is the standard exchange argument for lexicographic maximization.
