# 1.21 Apartment Hunting

> **Source:** [`src/main/kotlin/binarysearch/ApartmentHunting.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/binarysearch/ApartmentHunting.kt)
> **Pattern:** binary search + nearest-neighbor · **Gym page**

## The Problem

Consider a linear street consisting of `B` consecutive city blocks, where each block is represented as a mapping from amenity names to Boolean values indicating whether that amenity is present on the block (for example, a gym, a school, or a store). Given a list of **required amenities**, the **score** of a candidate block is defined as the *maximum* distance from that block to the nearest block providing each required amenity. The objective is to determine the index of the block that minimizes this maximum distance, returning `-1` if any required amenity is absent from the entire street.

- Constraints: $B \le 100$ in typical instances, with a small number of distinct amenities per block.

## Examples

```
Example 1
Input:
  blocks = [
    {gym: false, school: true,  store: false},  // block 0
    {gym: true,  school: false, store: false},  // block 1
    {gym: true,  school: true,  store: false},  // block 2
    {gym: false, school: true,  store: false},  // block 3
    {gym: false, school: true,  store: true}    // block 4
  ]
  requirements = [gym, school, store]
Output: 3
Explanation: For each block, compute the distance to the nearest block with each required amenity, then take the maximum:
  block 0: gym=1 (block 1), school=0 (block 0), store=4 (block 4) -> score = max(1, 0, 4) = 4
  block 1: gym=0 (block 1), school=1 (block 0), store=3 (block 4) -> score = max(0, 1, 3) = 3
  block 2: gym=0 (block 2), school=0 (block 2), store=2 (block 4) -> score = max(0, 0, 2) = 2
  block 3: gym=1 (block 2), school=0 (block 3), store=1 (block 4) -> score = max(1, 0, 1) = 1
  block 4: gym=2 (block 2), school=0 (block 4), store=0 (block 4) -> score = max(2, 0, 0) = 2
  Block 3 achieves the minimum score of 1.

Example 2
Input:
  blocks = [
    {gym: true,  school: false},  // block 0
    {gym: false, school: false}   // block 1
  ]
  requirements = [gym, school]
Output: -1
Explanation: No block on the street provides a school, so no candidate block can satisfy all required amenities. Returning -1 signals that no valid block exists.
```

<figure>
<img src="../figures/ch01_apartment_hunting.svg" alt="Apartment Hunting diagram"/>
</figure>

## Intuition: Reformulating Nearest Distance as Binary Search

Walk through the 5-block street in the example above and list the block indices where each amenity appears: `gym -> [1, 2]`, `school -> [0, 2, 3, 4]`, and `store -> [4]`. To score candidate block `3`, there is no need to scan the entire street. For `gym`, block `3` falls just past the end of `[1, 2]`, so the closest gym is at index `2` (distance `3 - 2 = 1`). For `school`, index `3` is present in `[0, 2, 3, 4]` (distance `0`). For `store`, index `3` falls just before `[4]`, so the closest store is at index `4` (distance `4 - 3 = 1`). The block's score is the worst of those three distances: `max(1, 0, 1) = 1`.

Formally, let $B$ be the number of blocks on the street, $A$ the number of amenities recorded per block, $R$ the number of required amenities, and $K$ the maximum number of blocks providing any single amenity. A direct all-pairs evaluation inspects every block and every required amenity by scanning the entire street, running in $O(B^2 R)$ time. Separating indexing from querying eliminates those repeated linear scans in two stages:

1. **Inverted amenity indexing:** In a single linear pass over the street, construct for each amenity a sorted list of block indices where that amenity is present. Because blocks are visited in increasing index order, each list is naturally sorted without additional sorting overhead, requiring $O(B \cdot A)$ time.
2. **Binary-search nearest-neighbor lookup:** For any candidate block `b` and required amenity, the closest block offering that amenity must be one of the immediate neighbors of `b` in that amenity's sorted index list. A binary search locates the insertion point of `b` in $O(\log K)$ time, after which examining at most the two elements adjacent to the insertion point yields the exact minimum distance.

The score of block `b` is then the maximum of these nearest-neighbor distances over all $R$ required amenities, costing $O(R \log K)$ per block and $O(B R \log K)$ overall. In the algorithm, this means the outer loop evaluates each block, the inner loop runs one binary search per required amenity, and each search inspects only the two list entries bracketing the insertion point. The binary search acts as a standard lower-bound subroutine, reusing the same insertion-point principle introduced in [1.18](search-insert-position.md).

The accompanying reference implementation also demonstrates the standard insertion-point encoding `-(low + 1)` on an unsuccessful lookup, which makes the left and right candidate distance checks explicit and self-contained.

## Approach 1: Brute Force (All-Pairs Scan)

For each candidate block and each required amenity, scan all `B` blocks to compute the minimum distance to that amenity, and track the block with the smallest maximum distance. This requires $O(B^2 R)$ time and $O(1)$ auxiliary space. While straightforward and useful as a correctness baseline for testing, it fails to exploit the monotonic ordering of block indices.

## Approach 2: Amenity Index Lists with Binary-Search Nearest Neighbor (Optimal)

```kotlin
/**
 * @param blocks      each block maps amenity name -> presence (true/false)
 * @param requirements the amenities the apartment must be near
 * @return            the index of the block minimizing the max distance to every
 *                    required amenity, or -1 if any required amenity is absent citywide
 */
fun findBestBlock(blocks: List<Map<String, Boolean>>, requirements: List<String>): Int {
    // Step 1: amenity -> sorted list of blocks that have it.
    val amenityMap = mutableMapOf<String, MutableList<Int>>()
    blocks.forEachIndexed { index, block ->
        block.forEach { (amenity, present) ->
            if (present) {
                amenityMap.getOrPut(amenity) { mutableListOf() }.add(index)
            }
        }
    }

    // Any missing requirement makes the whole hunt impossible.
    requirements.forEach {
        if (amenityMap[it].isNullOrEmpty()) return -1
    }

    // Step 2: for each block, max over requirements of the nearest distance.
    var bestBlock = -1
    var bestMaxDistance = Int.MAX_VALUE

    blocks.forEachIndexed { index, _ ->
        val maxDistance = requirements
            .map { amenity -> closestDistance(index, amenityMap[amenity]!!) }
            .maxOrNull()!!

        if (maxDistance < bestMaxDistance) {
            bestMaxDistance = maxDistance
            bestBlock = index
        }
    }
    return bestBlock
}

/**
 * @param blockIndex      the block we are scoring
 * @param blocksWithAmenity the sorted list of blocks that have the amenity
 * @return                the minimum distance from blockIndex to a block with the amenity
 */
fun closestDistance(blockIndex: Int, blocksWithAmenity: List<Int>): Int {
    val pos = blocksWithAmenity.binarySearch(blockIndex)   // standard lower-bound search
    return if (pos >= 0) 0                                  // the block itself has it
    else {
        val insertPoint = -pos - 1
        val leftDistance = if (insertPoint > 0) blockIndex - blocksWithAmenity[insertPoint - 1] else Int.MAX_VALUE
        val rightDistance = if (insertPoint < blocksWithAmenity.size) blocksWithAmenity[insertPoint] - blockIndex else Int.MAX_VALUE
        minOf(leftDistance, rightDistance)
    }
}
```

> The implementations in the other languages rely on their respective standard-library binary search routines that report an insertion point. Kotlin's `binarySearch` returns `-insertionPoint - 1` when the key is absent (matching Java's `Collections.binarySearch` convention), which `closestDistance` decodes directly to inspect the two surrounding candidates.

```java
import java.util.*;

public class ApartmentHunting {
    /**
     * @param blocks       each block maps amenity name -> presence
     * @param requirements the amenities the apartment must be near
     * @return             index of the optimal block, or -1 if a requirement is missing citywide
     */
    public int findBestBlock(List<Map<String, Boolean>> blocks, List<String> requirements) {
        Map<String, List<Integer>> amenityMap = new HashMap<>();

        for (int i = 0; i < blocks.size(); i++) {
            for (Map.Entry<String, Boolean> e : blocks.get(i).entrySet()) {
                if (e.getValue()) {
                    amenityMap.computeIfAbsent(e.getKey(), k -> new ArrayList<>()).add(i);
                }
            }
        }

        for (String req : requirements) {
            if (!amenityMap.containsKey(req)) return -1;
        }

        int bestBlock = -1, bestScore = Integer.MAX_VALUE;

        for (int i = 0; i < blocks.size(); i++) {
            int score = 0;

            for (String req : requirements) {
                score = Math.max(score, closestDistance(i, amenityMap.get(req)));
            }
            if (score < bestScore) { bestScore = score; bestBlock = i; }
        }

        return bestBlock;
    }

    /**
     * @param blockIndex the block being scored
     * @param blocksWithAmenity sorted list of blocks having the amenity
     * @return           minimum distance to such a block
     */
    private int closestDistance(int blockIndex, List<Integer> blocksWithAmenity) {
        int pos = Collections.binarySearch(blocksWithAmenity, blockIndex);
        if (pos >= 0) return 0;
        int insertPoint = -pos - 1;
        int left = insertPoint > 0 ? blockIndex - blocksWithAmenity.get(insertPoint - 1) : Integer.MAX_VALUE;
        int right = insertPoint < blocksWithAmenity.size() ? blocksWithAmenity.get(insertPoint) - blockIndex : Integer.MAX_VALUE;
        return Math.min(left, right);
    }
}
```

```cpp
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <climits>

class ApartmentHunting {
public:
    /**
     * @param blocks       each block maps amenity name -> presence
     * @param requirements the amenities the apartment must be near
     * @return             index of the optimal block, or -1 if a requirement is missing citywide
     */
    int findBestBlock(const std::vector<std::map<std::string, bool>>& blocks,
                      const std::vector<std::string>& requirements) {
        std::map<std::string, std::vector<int>> amenityMap;

        for (int i = 0; i < (int)blocks.size(); i++) {
            for (const auto& [amenity, present] : blocks[i]) {
                if (present) amenityMap[amenity].push_back(i);
            }
        }

        for (const auto& req : requirements) {
            if (!amenityMap.count(req)) return -1;
        }

        int bestBlock = -1, bestScore = INT_MAX;

        for (int i = 0; i < (int)blocks.size(); i++) {
            int score = 0;

            for (const auto& req : requirements) {
                score = std::max(score, closestDistance(i, amenityMap[req]));
            }
            if (score < bestScore) { bestScore = score; bestBlock = i; }
        }

        return bestBlock;
    }

private:
    /**
     * @param blockIndex       the block being scored
     * @param blocksWithAmenity sorted list of blocks having the amenity
     * @return                 minimum distance to such a block
     */
    int closestDistance(int blockIndex, const std::vector<int>& blocksWithAmenity) {
        auto it = std::lower_bound(blocksWithAmenity.begin(), blocksWithAmenity.end(), blockIndex);
        if (it != blocksWithAmenity.end() && *it == blockIndex) return 0;
        int left = INT_MAX, right = INT_MAX;
        if (it != blocksWithAmenity.begin()) left = blockIndex - *(it - 1);
        if (it != blocksWithAmenity.end())  right = *it - blockIndex;
        return std::min(left, right);
    }
};
```

```python
from bisect import bisect_left

def find_best_block(blocks: list[dict[str, bool]], requirements: list[str]) -> int:
    """
    @param blocks:       each block maps amenity name -> presence
    @param requirements: the amenities the apartment must be near
    @return:             index of the optimal block, or -1 if a requirement is missing citywide
    """
    amenity_map: dict[str, list[int]] = {}

    for index, block in enumerate(blocks):
        for amenity, present in block.items():
            if present:
                amenity_map.setdefault(amenity, []).append(index)

    for req in requirements:
        if req not in amenity_map:
            return -1

    def closest_distance(block_index: int, positions: list[int]) -> int:
        """
        @param block_index: the block being scored
        @param positions:   sorted list of blocks having the amenity
        @return:            minimum distance to such a block
        """
        pos = bisect_left(positions, block_index)
        if pos < len(positions) and positions[pos] == block_index:
            return 0
        left = block_index - positions[pos - 1] if pos > 0 else float("inf")
        right = positions[pos] - block_index if pos < len(positions) else float("inf")
        return min(left, right)

    best_block, best_score = -1, float("inf")

    for index in range(len(blocks)):
        score = max(closest_distance(index, amenity_map[req]) for req in requirements)
        if score < best_score:
            best_score, best_block = score, index

    return best_block
```

```rust
use std::collections::HashMap;

impl Solution {
    /// @param blocks       each block maps amenity name -> presence
    /// @param requirements the amenities the apartment must be near
    /// @return             index of the optimal block, or -1 if a requirement is missing citywide
    pub fn find_best_block(
        blocks: Vec<HashMap<String, bool>>,
        requirements: Vec<String>,
    ) -> i32 {
        let mut amenity_map: HashMap<String, Vec<i32>> = HashMap::new();

        for (i, block) in blocks.iter().enumerate() {
            for (amenity, present) in block {
                if *present {
                    amenity_map.entry(amenity.clone()).or_default().push(i as i32);
                }
            }
        }

        for req in &requirements {
            if !amenity_map.contains_key(req) {
                return -1;
            }
        }

        let mut best_block = -1;
        let mut best_score = i32::MAX;

        for i in 0..blocks.len() as i32 {
            let mut score = 0;

            for req in &requirements {
                let positions = &amenity_map[req];
                score = score.max(Self::closest_distance(i, positions));
            }
            if score < best_score {
                best_score = score;
                best_block = i;
            }
        }

        best_block
    }

    /// @param block_index the block being scored
    /// @param positions   sorted list of blocks having the amenity
    /// @return            minimum distance to such a block
    fn closest_distance(block_index: i32, positions: &[i32]) -> i32 {
        match positions.binary_search(&block_index) {
            Ok(_) => 0,
            Err(insert_point) => {
                let left = if insert_point > 0 { block_index - positions[insert_point - 1] } else { i32::MAX };
                let right = if insert_point < positions.len() { positions[insert_point] - block_index } else { i32::MAX };
                left.min(right)
            }
        }
    }
}
```

## Dry Run

**Input:** the example street of five blocks given above. The preprocessing phase constructs the following sorted inverted lists:

```
gym    -> [1, 2]
school -> [0, 2, 3, 4]
store  -> [4]
```

The scoring phase then computes the nearest-neighbor distance for each block across every required amenity:

| Block | Gym | School | Store | Score (max) |
|---|---|---|---|---|
| 0 | \|0−1\|=1 | 0 | \|0−4\|=4 | **4** |
| 1 | 0 | \|1−2\|=1 | \|1−4\|=3 | **3** |
| 2 | 0 | 0 | \|2−4\|=2 | **2** |
| 3 | \|3−2\|=1 | 0 | \|3−4\|=1 | **1** (optimal) |
| 4 | \|4−2\|=2 | 0 | 0 | **2** |

Tracing `closestDistance(3, gym = [1, 2])`: binary search for `3` in `[1, 2]` reports a miss with insertion point `2`. The left neighbor yields `3 - 2 = 1`, while no right neighbor exists, returning `1`.

Tracing `closestDistance(3, store = [4])`: binary search for `3` in `[4]` reports a miss with insertion point `0`. No left neighbor exists, while the right neighbor yields `4 - 3 = 1`, returning `1`.

Block `3` achieves the minimum score of `1`, matching the expected output. Each lookup inspects only the two elements bracketing the insertion point rather than scanning the entire street.

## Complexity

**Preprocessing:** $O(B \cdot A)$ time to populate the sorted amenity index lists, where `A` is the number of amenities recorded per block.

**Scoring:** For each of the $B$ blocks and $R$ required amenities, one binary search executes over a sorted list of size at most $K$ (the maximum number of blocks providing any single amenity):

$$
T(B, R) = O(B \cdot R \cdot \log K), \qquad S = O(B \cdot A)
$$

Each factor maps directly to the code structure: the outer loop iterates over $B$ blocks, the inner loop checks $R$ required amenities, each lookup halves a sorted list of at most $K$ indices, and the inverted index stores at most $B \cdot A$ entries. For $B = 100$ and $R = 3$, the scoring phase performs roughly $100 \times 3 \times 7 \approx 2{,}100$ operations compared to $30{,}000$ for the all-pairs scan, and the relative speedup increases as the street length grows.

## Variants and Follow-Ups

- **Nearest-neighbor range queries:** The pattern of precomputing sorted position lists and locating adjacent elements via binary search generalizes to one-dimensional proximity and successor/predecessor queries, such as finding the closest occurrence of a target value or the nearest greater element in a static array.
- **Linear-time two-pass optimization ($O(B \cdot R)$):** For each required amenity, a left-to-right pass can record the distance to the nearest occurrence at or to the left of each block, followed by a right-to-left pass recording the distance to the nearest occurrence at or to the right. The block score is then `max` over all required amenities of `min(left[b], right[b])`. This eliminates the $\log K$ factor at the cost of performing full sweeps over the street, whereas the binary-search formulation trades that pass for a reusable inverted index.
- **Large requirement sets and repeated queries:** When the set of required amenities is large or multiple query subsets must be answered against the same street, precomputing `nearest[b][amenity]` for every amenity via the two-pass method reduces individual distance lookups to $O(1)$ time. Conversely, the binary-search index is advantageous when only a small fraction of all available amenities is queried.
