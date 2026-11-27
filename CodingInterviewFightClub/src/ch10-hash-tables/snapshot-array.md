# 10.27 Snapshot Array

> **Source**: [`src/main/kotlin/array/hashtable/SnapshotArray.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/array/hashtable/SnapshotArray.kt)
> **Pattern**: per-index history logs · **Core page**

## The Problem

Design a data structure `SnapshotArray(length)` that supports an array-like interface of length `length` (0-indexed, with every element initially set to `0`) with versioning:

- `set(index, val)`: sets the element at `index` to `val`.
- `snap()`: takes a snapshot of the array and returns the `snapId` (starting at `0` and incrementing by `1` on each call).
- `get(index, snapId)`: returns the value at `index` at the time the snapshot with identifier `snapId` was taken.

- Constraints: $1 \le \text{length} \le 5 \times 10^4$; $0 \le \text{index} < \text{length}$; $0 \le \text{val} \le 10^9$; at most $5 \times 10^4$ total calls; every `snapId` passed to `get` is strictly less than the number of prior `snap()` calls.

## Examples

```
Example 1
Input:  ["SnapshotArray", "set", "snap", "set", "get"]
        [[3], [0, 5], [], [0, 6], [0, 0]]
Output: [null, null, 0, null, 5]
Explanation:
  SnapshotArray(3) initializes [0, 0, 0] at snapId = 0.
  set(0, 5) updates index 0 to 5.
  snap() captures snapshot 0 as [5, 0, 0] and returns 0 (next snapId becomes 1).
  set(0, 6) updates index 0 to 6 for future snapshot 1.
  get(0, 0) queries index 0 at snapId 0 and returns 5.

Example 2
Input:  ["SnapshotArray", "set", "set", "snap", "snap", "get", "get"]
        [[2], [0, 4], [0, 9], [], [], [0, 1], [1, 1]]
Output: [null, null, null, 0, 1, 9, 0]
Explanation:
  Two writes to index 0 before the first snap() overwrite each other, leaving 9 at snapId 0.
  The second snap() records no new writes; get(0, 1) falls back to the floor key 0 -> 9.
  Index 1 was never modified, so get(1, 1) returns its initial value 0.
```

<figure>
<img src="../figures/ch10_snapshot_array.svg" alt="Snapshot Array diagram"/>
</figure>

## Intuition: Per-Index Change Logs with Floor Lookup

Consider `SnapshotArray(3)` followed by `set(0, 5)`, `snap()`, `set(0, 6)`, and `get(0, 0)`. Rather than cloning all three cells on `snap()`, record mutations only on the index that changed: index `0` stores the timestamped history `{0: 5, 1: 6}`, while untouched indices `1` and `2` keep only their initial `{0: 0}`. Calling `get(0, 0)` asks index `0`'s log for the latest write at or before timestamp `0`, returning `5`; calling `get(0, 1)` finds timestamp `1` and returns `6`.

Deep-copying an array of length $n$ on every call to `snap()` requires $\Theta(n)$ time and memory per snapshot. Across $S$ snapshots, total work and storage grow as $\Theta(n \cdot S)$. At the upper constraint bounds ($n = 5 \times 10^4$, $S = 5 \times 10^4$), full copies allocate up to $2.5 \times 10^9$ cells even when most indices never change between snapshots.

Formalizing versioning by timestamp explains the lookup rule. Because `snapId` increases monotonically ($0, 1, 2, \dots$), for any index $i$ and queried snapshot identifier $s$, the value of index $i$ at snapshot $s$ equals the value written by the most recent update to index $i$ whose recorded snapshot identifier $t$ satisfies $t \le s$. Letting $C_i$ denote the number of distinct snapshots that modified index $i$, maintaining an ordered per-index history log of `(snapId, val)` entries seeded with `(0, 0)` records only actual mutations in $O(1)$ space per write. In the algorithm, this monotonic ordering means `snap()` increments a single integer counter in $O(1)$ time, `set(index, val)` inserts `(snapId, val)` into `historyRecords[index]`, and `get(index, snapId)` executes a predecessor (floor) query (`floorEntry(snapId)`) for the greatest recorded key $t \le s$ in $O(\log C_i)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Monotonic snapshot identifiers induce a total temporal order on writes to each index. Storing per-index change logs `(snapId, val)` replaces $O(n)$ full-array snapshots with $O(1)$ counter increments, while `floorEntry(snapId)` (or binary search) retrieves the latest write at or before `snapId` in $O(\log C_i)$ time.

</div>

<div class="callout warn">
<span class="label">Multiple writes per snapshot</span>

Invoking `set(index, v1)` followed by `set(index, v2)` before the next `snap()` must expose `v2`, not `v1`, for the current `snapId`. Balanced trees (`TreeMap`, `std::map`, `BTreeMap`) overwrite the existing key `snapId` in place; append-only lists (such as the Python implementation) must query `bisect_right` with `(snap_id, float("inf"))` so the search lands on the last appended entry for `snap_id`.

</div>

Tracing `SnapshotArray(3)` through `set(0, 5)`, `snap()`, `set(0, 6)`, `get(0, 0)`, and `get(0, 1)` shows how per-index history evolves without copying indices `1` and `2`:

| Operation | `snapId` (after) | `historyRecords[0]` | Return value |
| :--- | :--- | :--- | :--- |
| `SnapshotArray(3)` | `0` | `{0: 0}` | `null` |
| `set(0, 5)` | `0` | `{0: 5}` | `null` |
| `snap()` | `1` | `{0: 5}` | `0` |
| `set(0, 6)` | `1` | `{0: 5, 1: 6}` | `null` |
| `get(0, 0)` | `1` | `{0: 5, 1: 6}` | `5` (floor key `0`) |
| `get(0, 1)` | `1` | `{0: 5, 1: 6}` | `6` (floor key `1`) |

The core operations translate directly into three compact methods:

```kotlin
private var snapId = 0
private val historyRecords = Array(length) { TreeMap<Int, Int>().apply { put(0, 0) } }

fun set(index: Int, `val`: Int) {
    historyRecords[index][snapId] = `val`
}

fun snap(): Int {
    return snapId++
}

fun get(index: Int, snapId: Int): Int {
    return historyRecords[index].floorEntry(snapId)?.value ?: 0
}
```

**Why change logs outperform full copies.** Copying the entire array on every snapshot requires $O(n \cdot \text{snaps})$ time and space. Storing per-index change logs uses $O(\text{changes})$ space overall, illustrating the space-time tradeoff discussed in [Chapter 18](../ch18-design-caches/pattern-primer.md), while the floor lookup directly retrieves the last write at or before the requested snapshot.

## Approach 1: Full Array Copies per Snapshot ($O(n)$ per Snap)

Deep-copying the entire array on each call to `snap()` provides $O(1)$ reads, but incurs $O(n)$ time and memory per snapshot. Under the problem constraints, this exceeds both time and memory limits.

## Approach 2: Per-Index History Logs (Optimal)

```kotlin
class SnapshotArray(length: Int) {
    private var snapId = 0
    private val historyRecords = Array(length) { TreeMap<Int, Int>().apply { put(0, 0) } }

    /**
     * @param index index to set
     * @param val   value
     */
    fun set(index: Int, `val`: Int) {
        historyRecords[index][snapId] = `val`
    }

    /**
     * @return the new snapshot id
     */
    fun snap(): Int {
        return snapId++
    }

    /**
     * @param index  index to read
     * @param snapId snapshot id
     * @return       value at that snapshot
     */
    fun get(index: Int, snapId: Int): Int {
        return historyRecords[index].floorEntry(snapId)?.value ?: 0
    }
}
```

```java
import java.util.*;

public class SnapshotArray {
    private int snapId = 0;
    private final TreeMap<Integer, Integer>[] history;

    @SuppressWarnings("unchecked")
    public SnapshotArray(int length) {
        history = new TreeMap[length];

        for (int i = 0; i < length; i++) {
            history[i] = new TreeMap<>();
            history[i].put(0, 0);
        }
    }

    /**
     * @param index index to set
     * @param val   value
     */
    public void set(int index, int val) {
        history[index].put(snapId, val);
    }

    /**
     * @return the new snapshot id
     */
    public int snap() {
        return snapId++;
    }

    /**
     * @param index  index to read
     * @param snapId snapshot id
     * @return       value at that snapshot
     */
    public int get(int index, int snapId) {
        Map.Entry<Integer, Integer> entry = history[index].floorEntry(snapId);
        return entry == null ? 0 : entry.getValue();
    }
}
```

```cpp
#include <map>
#include <vector>

class SnapshotArray {
    std::vector<std::map<int, int>> history;
    int snapId = 0;

public:
    SnapshotArray(int length) : history(length) {
        for (auto& h : history) h[0] = 0;
    }

    /**
     * @param index index to set
     * @param val   value
     */
    void set(int index, int val) {
        history[index][snapId] = val;
    }

    /**
     * @return the new snapshot id
     */
    int snap() {
        return snapId++;
    }

    /**
     * @param index  index to read
     * @param snapId snapshot id
     * @return       value at that snapshot
     */
    int get(int index, int snapId) {
        auto it = history[index].upper_bound(snapId);
        if (it == history[index].begin()) return 0;
        return std::prev(it)->second;
    }
};
```

```python
from bisect import bisect_right

class SnapshotArray:
    def __init__(self, length: int):
        self.logs = [[(0, 0)] for _ in range(length)]   # (snap, value)
        self.snap_id = 0

    def set(self, index: int, val: int) -> None:
        self.logs[index].append((self.snap_id, val))

    def snap(self) -> int:
        self.snap_id += 1
        return self.snap_id - 1

    def get(self, index: int, snap_id: int) -> int:
        logs = self.logs[index]
        i = bisect_right(logs, (snap_id, float("inf"))) - 1
        return logs[i][1]
```

```rust
use std::collections::BTreeMap;

struct SnapshotArray {
    history: Vec<BTreeMap<i32, i32>>,
    snap_id: i32,
}

impl SnapshotArray {
    fn new(length: i32) -> Self {
        Self {
            history: vec![BTreeMap::from([(0, 0)]); length as usize],
            snap_id: 0,
        }
    }

    /// @param index index to set
    /// @param val   value
    fn set(&mut self, index: i32, val: i32) {
        self.history[index as usize].insert(self.snap_id, val);
    }

    /// @return the new snapshot id
    fn snap(&mut self) -> i32 {
        let id = self.snap_id;
        self.snap_id += 1;
        id
    }

    /// @param index   index to read
    /// @param snap_id snapshot id
    /// @return        value at that snapshot
    fn get(&self, index: i32, snap_id: i32) -> i32 {
        self.history[index as usize]
            .range(..=snap_id)
            .next_back()
            .map_or(0, |(_, &v)| v)
    }
}
```

## Dry Run

**Input:** `SnapshotArray(3)`, `set(0, 5)`, `snap()`, `set(0, 6)`, `get(0, 0)`.

```
set(0, 5): log[0] = [(0,5)].
snap(): returns 0, snapId=1.
set(0, 6): log[0] = [(0,5),(1,6)].
get(0, 0): floor(0) = 5 ✓
```

## Complexity

**Time.** Let $C$ denote the number of updates to an index. Both `set` and `get` run in logarithmic time with a balanced search tree (`snap` runs in $O(1)$):

$$
T = O(\log C)
$$

**Space.** Proportional to the initial array length plus the total number of `set` operations:

$$
S = O(\text{total changes})
$$

## Variants and Follow-Ups

- **Design A Stack With Increment Operations** ([18.7](../ch18-design-caches/design-a-stack-with-increment-operations.md)): applies a similar deferred-update design pattern.
- **Interview follow-up:** "Why avoid copying the array on each snapshot?" With up to $5 \times 10^4$ snapshots and array length up to $5 \times 10^4$, full copies would require up to $2.5 \times 10^9$ cells. Per-index logs record only *changes*, and a floor lookup resolves any historical snapshot in $O(\log C)$ time.
