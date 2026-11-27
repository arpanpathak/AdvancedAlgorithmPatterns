# 18.25 Streamer Leaderboard (Ordered Scores)

> **Source:** [`src/main/kotlin/tree/bst/StreamerRanking.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/StreamerRanking.kt)
> **Pattern:** score-keyed TreeMap of ID sets · **Core page**

## The Problem

Design a real-time leaderboard `Leaderboard` for a streaming platform whose streamers update viewer counts (`score`) continuously. The data structure must support:

- `updateScore(id, newScore)`: inserts streamer `id` with score `newScore` if absent, or moves streamer `id` from its previous score bucket to `newScore` (pruning the old bucket if it becomes empty).
- `getStreamerAtRank(k)`: returns the streamer `id` at 1-based rank `k`, where rank `1` corresponds to the highest score and ties within a score bucket follow the bucket's iteration order (insertion order in Kotlin's `LinkedHashSet`), or `null` if $k < 1$ or $k$ exceeds the total number of active streamers.
- `getRank(id)` (natural extension): returns the current 1-based rank of streamer `id`.

- Constraints: up to $10^6$ active streamers; $S$ distinct active scores; scores are 32-bit signed integers; `updateScore` targets $O(\log S)$ time.

## Examples

### Example 1 (Tied Scores, Rank Lookup, and Bucket Pruning on Promotion)

- **Input:**
  ```
  ["Leaderboard", "updateScore", "updateScore", "updateScore", "getStreamerAtRank", "getStreamerAtRank", "updateScore", "getStreamerAtRank"]
  [[], ["alice", 500], ["bob", 300], ["carol", 500], [1], [3], ["bob", 900], [1]]
  ```
- **Output:** `[null, null, null, null, "alice", "bob", null, "bob"]`
- **Explanation:** After inserting `("alice", 500)`, `("bob", 300)`, and `("carol", 500)`, `scores = {alice: 500, bob: 300, carol: 500}` and descending `tree = {500: {alice, carol}, 300: {bob}}`. `getStreamerAtRank(1)` enters bucket `500` (`0 + 2 >= 1`) and returns its first element `"alice"`. `getStreamerAtRank(3)` skips the `2` streamers in bucket `500` (`countSoFar = 2`), enters bucket `300` (`2 + 1 >= 3`), and returns `"bob"`. Calling `updateScore("bob", 900)` removes `"bob"` from bucket `300`, deletes empty key `300`, and inserts `"bob"` into bucket `900`, leaving `tree = {900: {bob}, 500: {alice, carol}}`. Therefore `getStreamerAtRank(1)` returns `"bob"`.

### Example 2 (Score Demotion and Out-of-Bounds Rank Query)

- **Input:**
  ```
  ["Leaderboard", "updateScore", "updateScore", "updateScore", "getStreamerAtRank", "getStreamerAtRank", "getStreamerAtRank"]
  [[], ["alice", 800], ["bob", 600], ["alice", 400], [1], [2], [5]]
  ```
- **Output:** `[null, null, null, null, "bob", "alice", null]`
- **Explanation:** Inserting `("alice", 800)` and `("bob", 600)` produces `tree = {800: {alice}, 600: {bob}}`. Calling `updateScore("alice", 400)` looks up `scores["alice"] = 800`, removes `"alice"` from bucket `800`, prunes empty bucket `800`, and inserts `"alice"` into bucket `400`, giving `tree = {600: {bob}, 400: {alice}}`. `getStreamerAtRank(1)` returns `"bob"`, `getStreamerAtRank(2)` skips bucket `600` (`countSoFar = 1`) and returns `"alice"`, and `getStreamerAtRank(5)` finishes iterating all buckets (`countSoFar = 2 < 5`) and returns `null`.

<figure>
<img src="../figures/ch18_streamer_leaderboard.svg" alt="Streamer Leaderboard (Ordered Scores) diagram"/>
</figure>

## Intuition: Dual Indexing via Score Lookup and Descending Score Buckets

Trace `alice (500)`, `bob (300)`, and `carol (500)`. Grouping streamers by score in a descending map yields bucket `500 -> {alice, carol}` followed by bucket `300 -> {bob}`, so `getStreamerAtRank(3)` skips the `2` streamers in bucket `500` and returns `"bob"` from bucket `300`. When `bob` jumps to `900`, a reverse hash map `scores["bob"] = 300` locates `bob`'s old bucket in $O(1)$ time, removes `"bob"`, deletes the now-empty `300` bucket, and inserts `"bob"` into bucket `900` at rank `1`.

Across $n$ total streamers with $S$ distinct scores, a single hash map `Map<id, score>` answers score lookups in $O(1)$ time, but answering `getRank(id)` or `getStreamerAtRank(k)` requires scanning or sorting all $n$ entries in $O(n \log n)$ time per query, which collapses under high update rates. Conversely, storing entries only in a score-ordered `TreeMap` prevents $O(1)$ removal of a streamer's previous score during `updateScore(id, newScore)` because the old score is unknown without a reverse index.

<div class="callout keyidea">
<span class="label">Key idea</span>

Couple a hash map `scores: id -> score` with a descending `TreeMap<score, Set<id>>`. On `updateScore(id, newScore)`, `scores[id]` locates the old score bucket in $O(1)$ so `id` can be detached and re-inserted into `tree[newScore]` in $O(\log S)$ time (where $S$ is the number of distinct scores). Mapping each score to a *set* of identifiers handles score ties natively without overwriting co-ranked streamers.

</div>

The state progression below traces score updates and rank queries across three streamers:

| Operation | `scores` Map | `tree` (Descending Buckets) | Query Result |
|---|---|---|---|
| `updateScore("alice", 500)` | `{alice: 500}` | `{500: {alice}}` | void |
| `updateScore("bob", 300)` | `{alice: 500, bob: 300}` | `{500: {alice}, 300: {bob}}` | void |
| `updateScore("carol", 500)` | `{alice: 500, bob: 300, carol: 500}` | `{500: {alice, carol}, 300: {bob}}` | void |
| `getStreamerAtRank(3)` | unchanged | bucket `500` has 2; bucket `300` holds rank 3 | `"bob"` |
| `updateScore("bob", 900)` | `{alice: 500, bob: 900, carol: 500}` | `{900: {bob}, 500: {alice, carol}}` | bucket `300` pruned |
| `getStreamerAtRank(1)` | unchanged | bucket `900` holds rank 1 | `"bob"` |

<div class="callout warn">
<span class="label">Boundary trap</span>

Always delete empty score buckets (`if (streamers.isEmpty()) tree.remove(oldScore)`) when moving a streamer to a new score. Leaving empty sets in `tree` leaks memory proportional to the number of historical distinct scores and degrades rank traversal over stale keys.

</div>

**Why a balanced BST (`TreeMap`) rather than a heap?** A binary max-heap provides $O(1)$ access only to the maximum element; it cannot efficiently answer arbitrary rank queries (such as retrieving the 7th-ranked streamer or computing a specific streamer's rank), and modifying an existing streamer's score requires either linear search or lazy-deletion bookkeeping. A balanced binary search tree keeps all distinct scores ordered at all times, supports range traversals, and processes score updates in $O(\log S)$ time. Augmenting each BST node with subtree counts (an order-statistic tree) further reduces `getStreamerAtRank(k)` and `getRank(id)` to $O(\log n)$.

## Approach 1: Scan and Sort Per Query

Storing only `(id, score)` entries in a hash map and sorting all pairs on every `getRank` or `getStreamerAtRank` call is functionally correct, but incurs $O(n \log n)$ time per query, which collapses under high update and query throughput.

## Approach 2: Score-Keyed TreeMap of ID Sets

```kotlin
import java.util.TreeMap

class Leaderboard {
    // Maps StreamerID -> Score for O(1) lookup
    private val scores = mutableMapOf<String, Int>()

    // Maps Score -> Set of StreamerIDs (ordered by Score Descending)
    private val tree = TreeMap<Int, MutableSet<String>>(compareByDescending { it })

    fun updateScore(id: String, newScore: Int) {
        // 1. Remove the old score entry if it exists
        scores[id]?.let { oldScore ->
            tree[oldScore]?.let { streamers ->
                streamers.remove(id)
                if (streamers.isEmpty()) tree.remove(oldScore)
            }
        }

        // 2. Update the lookup map
        scores[id] = newScore

        // 3. Insert into the score tree
        tree.getOrPut(newScore) { mutableSetOf() }.add(id)
    }

    fun getStreamerAtRank(k: Int): String? {
        var countSoFar = 0

        // Iterate through scores (High -> Low)
        for ((score, streamers) in tree) {
            // Check if the k-th rank falls within this score bucket
            if (countSoFar + streamers.size >= k) {
                // k is 1-based: index within the bucket = k - count before - 1
                return streamers.elementAt(k - countSoFar - 1)
            }
            countSoFar += streamers.size
        }
        return null   // k is out of bounds
    }
}
```

```python
from sortedcontainers import SortedDict  # balanced-BST-backed ordered map

class Leaderboard:
    def __init__(self):
        self.scores = {}                        # id -> score
        self.tree = SortedDict()                # score -> set of ids (descending)

    def update_score(self, sid, new_score):
        if sid in self.scores:                  # remove old bucket entry
            old = self.scores[sid]
            self.tree[old].discard(sid)
            if not self.tree[old]:
                del self.tree[old]
        self.scores[sid] = new_score
        self.tree.setdefault(new_score, set()).add(sid)

    def get_streamer_at_rank(self, k):
        seen = 0

        for score in reversed(self.tree):       # high -> low
            bucket = self.tree[score]
            if seen + len(bucket) >= k:
                return sorted(bucket)[k - seen - 1]
            seen += len(bucket)

        return None
```

```java
import java.util.*;

class Leaderboard {
    private final Map<String, Integer> scores = new HashMap<>();
    private final TreeMap<Integer, Set<String>> tree =
            new TreeMap<>(Collections.reverseOrder());   // score -> ids, descending

    /**
     * @param id    streamer id
     * @param score new viewer count
     */
    public void updateScore(String id, int score) {
        Integer old = scores.get(id);
        if (old != null) {
            Set<String> bucket = tree.get(old);
            bucket.remove(id);
            if (bucket.isEmpty()) tree.remove(old);
        }
        scores.put(id, score);
        tree.computeIfAbsent(score, k -> new HashSet<>()).add(id);
    }

    /**
     * @param k 1-based rank
     * @return  streamer at that rank, or null if out of range
     */
    public String getStreamerAtRank(int k) {
        int seen = 0;

        for (Map.Entry<Integer, Set<String>> e : tree.entrySet()) {
            Set<String> bucket = e.getValue();
            if (seen + bucket.size() >= k) {
                for (String s : bucket) {
                    if (seen == k - 1) return s;
                    seen++;
                }
            }
            seen += bucket.size();
        }

        return null;
    }
}
```

## Implementation Mechanics

1. **Evicting from the previous score bucket:** In `scores[id]?.let { oldScore -> ... }`, an update for an existing streamer first locates the old score bucket, removes `id`, and deletes the bucket key from the `TreeMap` if the set becomes empty. Pruning empty buckets prevents stale score keys from accumulating indefinitely and preserves accurate tree size and traversal bounds.
2. **Inserting into the target score bucket:** Calling `tree.getOrPut(newScore) { mutableSetOf() }.add(id)` creates the new score bucket on demand and inserts `id`. Because the `TreeMap` uses a descending comparator (`compareByDescending { it }`), forward iteration begins at the highest score (rank `1`).
3. **Accumulating bucket sizes during rank lookup:** `getStreamerAtRank(k)` maintains a running total `countSoFar` of streamers in higher-scoring buckets. Once `countSoFar + streamers.size >= k`, the target rank lies inside the current bucket, and `elementAt(k - countSoFar - 1)` converts the 1-based global rank into a 0-based offset within that bucket.
4. **Tie-breaking semantics:** Ties within a score bucket follow the iteration order of the underlying `Set` implementation (insertion order for Kotlin's `LinkedHashSet` created by `mutableSetOf()`, or arbitrary order for Java's `HashSet`). Substituting a `TreeSet` enforces deterministic lexicographical tie-breaking by streamer ID without altering the outer architecture.

**Scaling rank queries to $O(\log n)$:** The linear bucket traversal in `getStreamerAtRank` takes $O(S)$ time in the number of distinct scores, which is clean for moderate cardinalities. At production scale with millions of distinct scores, replacing the `TreeMap` with an **order-statistic tree** (a balanced BST where each node maintains the total count of elements in its subtree) answers both $k$-th rank selection and `getRank(id)` in $O(\log n)$ time when paired with a `Map<id, node>` reference table, as implemented in `tree/bst/OrderedStatisticsTree.kt`.

## Dry Run

**Input:** Example 1 sequence (`updateScore("alice", 500)`, `updateScore("bob", 300)`, `updateScore("carol", 500)`, `getStreamerAtRank(1)`, `getStreamerAtRank(3)`, `updateScore("bob", 900)`, `getStreamerAtRank(1)`).

```
Op                          scores                             tree (descending)                      Return
---------------------------------------------------------------------------------------------------------------
updateScore("alice", 500)   {alice:500}                        {500:[alice]}                          void
updateScore("bob",   300)   {alice:500, bob:300}               {500:[alice], 300:[bob]}               void
updateScore("carol", 500)   {alice:500, bob:300, carol:500}    {500:[alice, carol], 300:[bob]}        void
getStreamerAtRank(1)        countSoFar=0; bucket 500 (sz 2):   0 + 2 >= 1 -> idx 1-0-1 = 0            "alice"
getStreamerAtRank(3)        skip 500 (countSoFar=2); 300 (1):  2 + 1 >= 3 -> idx 3-2-1 = 0            "bob"
updateScore("bob",   900)   old=300 -> remove bob, prune 300   {900:[bob], 500:[alice, carol]}        void
getStreamerAtRank(1)        countSoFar=0; bucket 900 (sz 1):   0 + 1 >= 1 -> idx 1-0-1 = 0            "bob"
```

Because `scores[id]` supplies the previous score in $O(1)$ time, `updateScore("bob", 900)` detaches `"bob"` from bucket `300` and prunes that empty key before inserting `"bob"` under `900`, keeping `tree` free of stale empty buckets during subsequent rank scans.

## Complexity

**Time.** `updateScore` performs at most two `TreeMap` lookups/modifications in $O(\log S)$ time, where $S$ denotes the number of distinct scores. `getStreamerAtRank` runs in $O(S)$ time using bucket traversal, or $O(\log n)$ time with an order-statistic tree:

$$
T_{\text{update}} = O(\log S), \qquad T_{\text{rank}} = O(S) \text{ (or } O(\log n) \text{ with OST)}
$$

**Space.** The hash map stores one entry per streamer, and the tree stores one bucket per distinct score with each streamer identifier appearing in exactly one bucket:

$$
S(n) = O(n)
$$

## Variants & follow-ups

- **Design A Number Container System ([10.31](../ch10-hash-tables/design-number-container-system.md)):** Uses the same dual-map pattern (entity-to-value plus value-to-ordered-set), querying the smallest index at a given value instead of the $k$-th rank.
- **Find Median From Data Stream ([7.2](../ch07-heaps/find-median-from-data-stream.md)):** Maintains two heaps to answer a single fixed rank query (the median), whereas the ordered-map or order-statistic tree architecture generalizes to arbitrary rank queries.
- **Ordered Statistics Tree (`tree/bst/OrderedStatisticsTree.kt`):** The subtree-size augmentation that eliminates the $O(S)$ rank walk and achieves $O(\log n)$ time for both `getStreamerAtRank` and `getRank`.
- **Interview follow-up:** When asked about tie handling, the bucketed design addresses ties structurally: multiple identifiers share a single score key, and the tie-breaking policy is isolated to the bucket's collection type (for example, `LinkedHashSet` for insertion order or `TreeSet` for lexicographical ID order).
