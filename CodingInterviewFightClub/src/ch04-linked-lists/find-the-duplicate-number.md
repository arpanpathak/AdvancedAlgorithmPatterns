# 4.6 Find The Duplicate Number

> **Source:** [`src/main/kotlin/array/cycle/FindTheDuplicateNumber.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/cycle/FindTheDuplicateNumber.kt)
> **Pattern:** Floyd's cycle detection on an implicit graph · **Core page**

## The Problem

Given an array `nums` of length $n + 1$ in which every integer lies in $[1, n]$, exactly one integer repeats (two or more times). Return the repeated integer without modifying `nums` and using $O(1)$ auxiliary space.

- **Constraints:** $1 \le n \le 10^5$; exactly one repeated value exists.

## Examples

**Example 1:**
- **Input:** `nums = [1, 3, 4, 2, 2]`
- **Output:** `2`
- **Explanation:** The array has length $n + 1 = 5$, so every element lies in $[1, 4]$. Values `1`, `3`, and `4` appear once each, while `2` appears twice (at indices `3` and `4`). Treating each index `i` as a node pointing to `nums[i]` yields `0 -> 1 -> 3 -> 2 -> 4 -> 2`, where both `3` and `4` point into `2`, identifying `2` as the unique duplicate.

**Example 2:**
- **Input:** `nums = [3, 1, 3, 4, 2]`
- **Output:** `3`
- **Explanation:** Here $n = 4$ and value `3` appears twice (at indices `0` and `2`), while `1`, `2`, and `4` each appear once. Following `i -> nums[i]` from index `0` traces `0 -> 3 -> 4 -> 2 -> 3`, entering the cycle at node `3`, so the output is `3`.

<figure>
<img src="../figures/ch04_find_the_duplicate_number.svg" alt="Find The Duplicate Number diagram"/>
</figure>

## Intuition: Array Values as Functional-Graph Pointers

Consider `nums = [1, 3, 4, 2, 2]`, which has $5$ positions (indices $0$ through $4$) holding values in $[1, 4]$. Treat each index $i$ as a linked-list node whose `next` pointer is `nums[i]`, and start walking from index `0`: `0 -> 1 -> 3 -> 2 -> 4 -> 2 -> 4 -> ...`. Because both index `3` and index `4` store `2`, two different arrows converge on node `2`, forming the exact entry point of the loop `2 -> 4 -> 2`. Meanwhile, because no array element equals `0`, no arrow ever points back to index `0`, so the walk always begins on an acyclic stem outside the cycle.

A hash-set baseline detects the repeated value in $O(n)$ time but consumes $O(n)$ auxiliary memory, while sorting or in-place sign-flipping mutates `nums`, violating the read-only constraint. A quadratic nested-loop scan preserves both constraints but degrades to $O(n^2)$ time.

Formally, let `nums` have length $n + 1$ (valid indices $\{0, 1, \dots, n\}$) with every value in $\{1, \dots, n\}$. The transition rule $i \mapsto \text{nums}[i]$ defines a **functional graph** (an implicit singly linked list where every vertex has out-degree $1$). By the pigeonhole principle, mapping $n + 1$ distinct indices into $n$ possible target values forces at least two distinct indices $i \ne j$ to share a common target value $x = \text{nums}[i] = \text{nums}[j]$:

- Vertex $0$ has in-degree $0$ (since $\text{nums}[k] \ge 1$ for every index $k$), so vertex $0$ lies strictly outside every cycle and forms the head of a stem entering a cycle.
- The duplicate value $x$ has in-degree at least $2$ (one edge arriving from the stem and at least one edge from within the cycle), making $x$ the exact **cycle entry vertex**.

Physically, advancing `slow = nums[slow]` steps one edge along this implicit list and advancing `fast = nums[nums[fast]]` steps two edges, reducing duplicate detection directly to Floyd's two-phase cycle-entry algorithm ([4.2](linked-list-cycle.md), [4.5](linked-list-cycle-ii.md)) over array indices rather than heap pointers:

```
slow = nums[0]; fast = nums[0]
Phase 1: slow = nums[slow]; fast = nums[nums[fast]]   // meet inside the cycle
Phase 2: slow = nums[0]; advance both by one step until slow == fast
```

<div class="callout keyidea">
<span class="label">Key idea</span>

Treating `i -> nums[i]` as a functional graph maps the duplicate value to a vertex with in-degree at least 2, which is the exact entry point of the cycle reachable from index $0$. Floyd's two-phase pointer algorithm recovers this entry point in $O(n)$ time and $O(1)$ space without mutating `nums`.

</div>

<div class="callout warn">
<span class="label">Initialization and Multiple-Duplicate Scope</span>

Both `slow` and `fast` must begin at the same starting vertex (either both at `0` or both at `nums[0]`) and advance at least once before checking `slow == fast`, so Phase 1 does not exit prematurely on iteration 0. This reduction holds even when the single duplicate value repeats three or more times, because all incoming edges still converge on the same cycle entry.

</div>

### State Progression

Tracing `nums = [1, 3, 4, 2, 2]` (functional graph `0 -> 1 -> 3 -> 2 -> 4 -> 2`, cycle entry at `2`):

| Phase | Step | `slow` | `fast` | Next Transition |
| :--- | :--- | :--- | :--- | :--- |
| Phase 1 | Init | `1` (`nums[0]`) | `1` (`nums[0]`) | Enter `while (true)` |
| Phase 1 | 1 | `3` (`nums[1]`) | `2` (`nums[nums[1]]`) | `slow != fast` |
| Phase 1 | 2 | `2` (`nums[3]`) | `2` (`nums[nums[2]]`) | `slow == fast` -> exit Phase 1 |
| Phase 2 | Init | `1` (`nums[0]`) | `2` | Reset `slow` to `nums[0]` |
| Phase 2 | 1 | `3` (`nums[1]`) | `4` (`nums[2]`) | `slow != fast` |
| Phase 2 | 2 | `2` (`nums[3]`) | `2` (`nums[4]`) | `slow == fast` -> return `2` |

## Approach 1: Hash Set or Sorting

Tracking seen values in a hash set uses $O(n)$ space, while sorting modifies the input array in place. Both violate the problem constraints.

## Approach 2: Floyd's Algorithm on the Implicit Graph (Optimal)

```kotlin
class FindTheDuplicateNumber {
    /**
     * @param nums length n+1, values in [1, n], exactly one duplicate
     * @return     the duplicate value
     */
    fun findDuplicate(nums: IntArray): Int {
        var slow = nums[0]
        var fast = nums[0]

        // Phase 1: Detect intersection point (inside the cycle)
        while (true) {
            slow = nums[slow]
            fast = nums[nums[fast]]
            if (slow == fast) break
        }

        // Phase 2: Find the entry to the cycle (the duplicate value)
        slow = nums[0]
        while (slow != fast) {
            slow = nums[slow]
            fast = nums[fast]
        }
        return slow
    }
}
```

```java
public class FindTheDuplicateNumber {
    /**
     * @param nums length n+1, values in [1, n], exactly one duplicate
     * @return     the duplicate value
     */
    public int findDuplicate(int[] nums) {
        int slow = nums[0], fast = nums[0];

        while (true) {                        // phase 1: meet inside the cycle
            slow = nums[slow];
            fast = nums[nums[fast]];
            if (slow == fast) break;
        }

        slow = nums[0];                       // phase 2: walk to the cycle entry

        while (slow != fast) {
            slow = nums[slow];
            fast = nums[fast];
        }

        return slow;
    }
}
```

```cpp
#include <vector>

class FindTheDuplicateNumber {
public:
    /**
     * @param nums length n+1, values in [1, n], exactly one duplicate
     * @return     the duplicate value
     */
    int findDuplicate(std::vector<int>& nums) {
        int slow = nums[0], fast = nums[0];

        while (true) {                        // phase 1: meet inside the cycle
            slow = nums[slow];
            fast = nums[nums[fast]];
            if (slow == fast) break;
        }

        slow = nums[0];                       // phase 2: walk to the cycle entry

        while (slow != fast) {
            slow = nums[slow];
            fast = nums[fast];
        }

        return slow;
    }
};
```

```python
def find_duplicate(nums: list[int]) -> int:
    """
    @param nums: length n+1, values in [1, n], exactly one duplicate
    @return:     the duplicate value
    """
    slow = fast = nums[0]

    while True:                            # phase 1: meet inside the cycle
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break

    slow = nums[0]                         # phase 2: walk to the cycle entry

    while slow != fast:
        slow = nums[slow]
        fast = nums[fast]

    return slow
```

```rust
impl Solution {
    /// @param nums length n+1, values in [1, n], exactly one duplicate
    /// @return     the duplicate value
    pub fn find_duplicate(nums: Vec<i32>) -> i32 {
        let mut slow = nums[0] as usize;
        let mut fast = nums[0] as usize;

        loop {                             // phase 1: meet inside the cycle
            slow = nums[slow] as usize;
            fast = nums[nums[fast] as usize] as usize;
            if slow == fast {
                break;
            }
        }

        slow = nums[0] as usize;           // phase 2: walk to the cycle entry

        while slow != fast {
            slow = nums[slow] as usize;
            fast = nums[fast] as usize;
        }
        slow as i32
    }
}
```

## Dry Run

**Input:** `nums = [1,3,4,2,2]` (indices $0 \dots 4$; functional graph: $0 \to 1 \to 3 \to 2 \to 4 \to 2$).

```
Phase 1: slow = fast = nums[0] = 1
  step 1: slow = nums[1] = 3,  fast = nums[nums[1]] = nums[3] = 2
  step 2: slow = nums[3] = 2,  fast = nums[nums[2]] = nums[4] = 2 -> meet at 2

Phase 2: slow = nums[0] = 1, fast = 2
  step 1: slow = nums[1] = 3,  fast = nums[2] = 4
  step 2: slow = nums[3] = 2,  fast = nums[4] = 2 -> meet at 2

Output: 2
```

In the functional graph $0 \to 1 \to 3 \to 2 \to 4 \to 2$, both index $3$ and index $4$ point to $2$, making $2$ the cycle entry. Phase 1 locates an arbitrary vertex inside the cycle; Phase 2 advances from index $0$ and the Phase 1 meeting point at unit speed until they coincide at the entry.

## Complexity

**Time.** Two linear traversals over the implicit graph:

$$
T(n) = O(n)
$$

**Space.** Two integer index variables, with no array mutation:

$$
S(n) = O(1)
$$

## Variants and Follow-Ups

- **Linked List Cycle II ([4.5](linked-list-cycle-ii.md)):** Executes the same two-phase algorithm over explicit linked-list pointers.
- **Binary search on value range:** Counting how many elements in `nums` are $\le \text{mid}$ via the pigeonhole principle solves the problem in $O(n \log n)$ time and $O(1)$ space without mutating the array.
- **Why Phase 1 alone is insufficient:** The Phase 1 meeting point can lie anywhere inside the cycle, whereas the duplicate value is specifically the cycle entry. Phase 2 is required to isolate that entry.
