# Order Statistic Tree for Streamers

> **Source:** [`src/main/kotlin/tree/bst/OrderedStatisticsTreeForStreamers.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/tree/bst/OrderedStatisticsTreeForStreamers.kt)
> **Pattern:** size-augmented BST (Order Statistic Tree) paired with a hash map · **Core page**

## The Problem

Design a real-time leaderboard `LeaderboardOrderedStatisticsTree` for a streaming platform supporting millions of streamers whose viewer counts (`score`) update continuously:

- `updateScore(id, newScore)`: inserts a new streamer `id` with score `newScore`, or replaces the existing score of streamer `id` if already present, maintaining subtree sizes in $O(\log n)$ time (on a balanced tree).
- `getStreamerAtRank(k)`: returns the streamer `id` at the 1-indexed $k$-th rank, where rank `1` corresponds to the highest score (breaking equal-score ties deterministically by streamer `id` when keyed by `(score, id)`), or `null` if $k < 1$ or $k > n$. Target time: $O(\log n)$.

- Constraints: $1 \le n \le 10^6$ active streamers; $1 \le k \le n$ for valid queries; scores are 32-bit signed integers.

## Examples

### Example 1 (Insertions, Rank Lookups, and Score Promotion)

- **Input:**
  ```
  ["LeaderboardOrderedStatisticsTree", "updateScore", "updateScore", "updateScore", "getStreamerAtRank", "getStreamerAtRank", "updateScore", "getStreamerAtRank", "getStreamerAtRank"]
  [[], ["alice", 500], ["bob", 800], ["carol", 650], [1], [2], ["alice", 900], [1], [3]]
  ```
- **Output:** `[null, null, null, null, "bob", "carol", null, "alice", "carol"]`
- **Explanation:** After inserting `("alice", 500)`, `("bob", 800)`, and `("carol", 650)`, the descending score order is `bob (800), carol (650), alice (500)` with `root.size = 3`. `getStreamerAtRank(1)` descends to the highest score `"bob"`, and `getStreamerAtRank(2)` returns `"carol"`. Next, `updateScore("alice", 900)` looks up `"alice"`'s old score `500` in the hash map, deletes `(500, "alice")`, and inserts `(900, "alice")`, changing the descending order to `alice (900), bob (800), carol (650)`. Consequently, `getStreamerAtRank(1)` returns `"alice"` and `getStreamerAtRank(3)` returns `"carol"`.

### Example 2 (Score Demotion and Out-of-Bounds Rank Queries)

- **Input:**
  ```
  ["LeaderboardOrderedStatisticsTree", "updateScore", "updateScore", "updateScore", "getStreamerAtRank", "getStreamerAtRank", "getStreamerAtRank"]
  [[], ["dave", 700], ["eve", 400], ["dave", 200], [1], [2], [3]]
  ```
- **Output:** `[null, null, null, null, "eve", "dave", null]`
- **Explanation:** Inserting `("dave", 700)` and `("eve", 400)` places `"dave"` at rank `1` and `"eve"` at rank `2`. Calling `updateScore("dave", 200)` deletes `(700, "dave")` and reinserts `(200, "dave")`, reversing the order to `eve (400), dave (200)` with total tree size `2`. `getStreamerAtRank(1)` returns `"eve"`, `getStreamerAtRank(2)` returns `"dave"`, and `getStreamerAtRank(3)` sees `k = 3 > root.size = 2` and returns `null`.

<figure>
<img src="../figures/ch18_order_statistic_tree_for_streamers.svg" alt="Order Statistic Tree for Streamers diagram"/>
</figure>

## Intuition

Consider three streamers in a BST ordered by score: root `"carol"` (`650`, `size = 3`), left child `"alice"` (`500`, `size = 1`), and right child `"bob"` (`800`, `size = 1`). Every node stores `size`: the total number of nodes in its subtree. To answer `getStreamerAtRank(2)` (second highest score), inspect the root's right subtree size: `rightSize = 1`. Because `2 == rightSize + 1`, the root `"carol"` itself is immediately rank 2 with zero traversal into either child. Asking for rank `3` sees `3 > rightSize + 1`, skips the entire right subtree plus the root in one step, and searches the left subtree for rank `3 - 1 - 1 = 1` (`"alice"`). Pairing this tree with a hash map `scores[id] = score` lets `updateScore(id, newScore)` locate and delete the old score before inserting the new score.

**Why the baseline fails.** A standard balanced BST (such as Java's `TreeMap`) supports $O(\log n)$ score updates, but lacks subtree sizes, so answering `getStreamerAtRank(k)` requires iterating through $k$ entries in $\Theta(k)$ time (up to $\Theta(n)$ for median or tail ranks). Conversely, a sorted array answers rank queries in $O(1)$ time, but score updates require shifting $\Theta(n)$ elements.

**Formal subtree-size invariant.** Every node $u$ in the Order Statistic Tree maintains the augmented field:

$$
u.\text{size} = \text{size}(u.\text{left}) + \text{size}(u.\text{right}) + 1, \qquad \text{size}(\text{null}) = 0
$$

Because scores are ordered left-to-right ($L < u \le R$) and rank `1` is the **highest** score, the number of streamers with scores strictly ahead of $u$ within $u$'s subtree is $r = \text{size}(u.\text{right})$. Therefore, `findKthLargest(u, k)` obeys three exhaustive branches:

1. If $k = r + 1$: return $u.\text{id}$.
2. If $k \le r$: recurse into `findKthLargest(u.right, k)`.
3. If $k > r + 1$: skip the $r$ right-subtree nodes and $u$ itself, recursing into `findKthLargest(u.left, k - r - 1)`.

On every `insert` and `delete`, recomputing `node.size` on the return path up the recursion restores the invariant in $O(1)$ per visited ancestor.

<div class="callout keyidea">
<span class="label">Key idea</span>

Augment each BST node with `size` (total nodes in its subtree) and pair the tree with an `id -> score` hash map. Subtree sizes turn $k$-th rank selection into a single root-to-leaf binary decision at every node, while the hash map enables deleting a streamer's previous score before reinserting the updated score.

</div>

<div class="callout warn">
<span class="label">Subtle Trap</span>

Two production edge cases merit attention. First, an unbalanced BST degrades to $O(n)$ height under monotone score updates; production leaderboards preserve $O(\log n)$ worst-case height using AVL or Red-Black rotations (updating `size` on rotated nodes in $O(1)$) or a Treap. Second, when two streamers share an identical score, keying deletion strictly by `score` can delete the wrong streamer; keying the BST by the composite tuple `(score, id)` makes every node uniquely addressable.

</div>

**Step-by-step state progression** on `alice=500`, `bob=800`, `carol=650`, then `updateScore("alice", 900)`:

| Step | Operation | `scores` Map | Tree Root `(id:score, size)` | `getStreamerAtRank(1)` |
| ---: | :--- | :--- | :--- | :--- |
| 1 | `updateScore("alice", 500)` | `{alice: 500}` | `(alice:500, sz=1)` | `"alice"` |
| 2 | `updateScore("bob", 800)` | `{alice: 500, bob: 800}` | `(alice:500, sz=2)` -> R `(bob:800, sz=1)` | `"bob"` |
| 3 | `updateScore("carol", 650)` | `{alice: 500, bob: 800, carol: 650}` | `(alice:500, sz=3)` -> R `(bob:800, sz=2)` -> L `(carol:650, sz=1)` | `"bob"` |
| 4 | `updateScore("alice", 900)` | `{alice: 900, bob: 800, carol: 650}` | delete `500`, insert `900`: `(bob:800, sz=3)` with L `(carol:650)` and R `(alice:900)` | `"alice"` |

## Approach 1: Score-Keyed `TreeMap` Without Subtree Sizes

Maintain a `HashMap<String, Int>` paired with a `TreeMap<Int, Set<String>>` (as in [Streamer Leaderboard](streamer-leaderboard.md)). Updates run in $O(\log n)$ time, and top-$k$ iteration runs in $O(k)$, but jumping directly to an arbitrary rank $k$ (such as the 50,000th streamer) requires linear $O(k)$ traversal.

## Approach 2: Size-Augmented Order Statistic Tree (Optimal)

```kotlin
/**
 * ==============================================================================
 * PROBLEM STATEMENT: Real-Time Streamer Leaderboard
 * ==============================================================================
 * Design a leaderboard system for a streaming platform with millions of users.
 * View counts (scores) update frequently.
 *
 * Requirements:
 * 1. updateScore(id, score): Update a streamer's score efficiently (O(log N)).
 * 2. getStreamerAtRank(k): Return the Streamer ID at the k-th rank.
 * (Rank 1 = Highest Score). Target: O(log N).
 * ==============================================================================
 */
class LeaderboardOrderedStatisticsTree {
    private val scores = mutableMapOf<String, Int>()
    private var root: TreeNode? = null

    class TreeNode(var score: Int, var id: String) {
        var left: TreeNode? = null
        var right: TreeNode? = null
        var size: Int = 1
    }

    fun updateScore(id: String, newScore: Int) {
        // 1. Remove old score if exists
        scores[id]?.let { oldScore ->
            root = delete(root, oldScore)
        }

        // 2. Insert new score
        scores[id] = newScore
        root = insert(root, newScore, id)
    }

    fun getStreamerAtRank(k: Int): String? = findKthLargest(root, k)

    // ------------------------------------------------------------------
    // TREE LOGIC (Using strict `when`)
    // ------------------------------------------------------------------

    private fun insert(node: TreeNode?, score: Int, id: String): TreeNode = when {
        node == null -> TreeNode(score, id)
        else -> {
            when {
                score < node.score -> node.left = insert(node.left, score, id)
                else -> node.right = insert(node.right, score, id)
            }
            // Update size on the way up
            node.size = (node.left?.size ?: 0) + (node.right?.size ?: 0) + 1
            node
        }
    }

    private fun delete(node: TreeNode?, score: Int): TreeNode? = when {
        node == null -> null
        score < node.score -> {
            node.left = delete(node.left, score)
            node.apply { size = (left?.size ?: 0) + (right?.size ?: 0) + 1 }
        }
        score > node.score -> {
            node.right = delete(node.right, score)
            node.apply { size = (left?.size ?: 0) + (right?.size ?: 0) + 1 }
        }
        else -> deleteNode(node) // Found the node to delete
    }

    private fun deleteNode(node: TreeNode): TreeNode? = when {
        node.left == null -> node.right
        node.right == null -> node.left
        else -> {
            // Two children: Swap with successor (Smallest in Right Subtree)
            val successor = minValueNode(node.right!!)
            node.score = successor.score
            node.id = successor.id
            node.right = delete(node.right, successor.score)
            node.apply { size = (left?.size ?: 0) + (right?.size ?: 0) + 1 }
        }
    }

    private fun minValueNode(node: TreeNode): TreeNode = when (node.left) {
        null -> node
        else -> minValueNode(node.left!!)
    }

    // Rank 1 = Highest Score, so we check RIGHT subtree first
    private fun findKthLargest(node: TreeNode?, k: Int): String? {
        if (node == null) return null

        val rightSize = node.right?.size ?: 0

        return when {
            k == rightSize + 1 -> node.id
            k <= rightSize -> findKthLargest(node.right, k)
            else -> findKthLargest(node.left, k - rightSize - 1)
        }
    }
}
```

```java
import java.util.*;

public class LeaderboardOrderedStatisticsTree {
    private static class Node {
        int score;
        String id;
        Node left, right;
        int size = 1;

        Node(int score, String id) {
            this.score = score;
            this.id = id;
        }
    }

    private final Map<String, Integer> scores = new HashMap<>();
    private Node root;

    public void updateScore(String id, int newScore) {
        Integer oldScore = scores.get(id);
        if (oldScore != null) {
            root = delete(root, oldScore, id);
        }
        scores.put(id, newScore);
        root = insert(root, newScore, id);
    }

    public String getStreamerAtRank(int k) {
        return findKthLargest(root, k);
    }

    private int sizeOf(Node node) { return node == null ? 0 : node.size; }

    private int compareKey(int scoreA, String idA, int scoreB, String idB) {
        if (scoreA != scoreB) return Integer.compare(scoreA, scoreB);
        return idA.compareTo(idB);
    }

    private Node insert(Node node, int score, String id) {
        if (node == null) return new Node(score, id);

        if (compareKey(score, id, node.score, node.id) < 0) {
            node.left = insert(node.left, score, id);
        } else {
            node.right = insert(node.right, score, id);
        }
        node.size = sizeOf(node.left) + sizeOf(node.right) + 1;
        return node;
    }

    private Node delete(Node node, int score, String id) {
        if (node == null) return null;

        int cmp = compareKey(score, id, node.score, node.id);
        if (cmp < 0) {
            node.left = delete(node.left, score, id);
        } else if (cmp > 0) {
            node.right = delete(node.right, score, id);
        } else {
            if (node.left == null) return node.right;
            if (node.right == null) return node.left;

            Node succ = minNode(node.right);
            node.score = succ.score;
            node.id = succ.id;
            node.right = delete(node.right, succ.score, succ.id);
        }
        node.size = sizeOf(node.left) + sizeOf(node.right) + 1;
        return node;
    }

    private Node minNode(Node node) {
        while (node.left != null) node = node.left;
        return node;
    }

    private String findKthLargest(Node node, int k) {
        if (node == null || k <= 0 || k > node.size) return null;

        int rightSize = sizeOf(node.right);
        if (k == rightSize + 1) return node.id;
        if (k <= rightSize) return findKthLargest(node.right, k);
        return findKthLargest(node.left, k - rightSize - 1);
    }
}
```

```cpp
#include <memory>
#include <optional>
#include <string>
#include <unordered_map>

class LeaderboardOrderedStatisticsTree {
    struct Node {
        int score;
        std::string id;
        std::unique_ptr<Node> left;
        std::unique_ptr<Node> right;
        int size = 1;

        Node(int s, std::string i) : score(s), id(std::move(i)) {}
    };

    std::unordered_map<std::string, int> scores;
    std::unique_ptr<Node> root;

    static int sizeOf(const std::unique_ptr<Node>& node) {
        return node ? node->size : 0;
    }

    static bool lessKey(int s1, const std::string& id1, int s2, const std::string& id2) {
        return s1 != s2 ? s1 < s2 : id1 < id2;
    }

    static std::unique_ptr<Node> insert(std::unique_ptr<Node> node, int score, const std::string& id) {
        if (!node) return std::make_unique<Node>(score, id);

        if (lessKey(score, id, node->score, node->id)) {
            node->left = insert(std::move(node->left), score, id);
        } else {
            node->right = insert(std::move(node->right), score, id);
        }
        node->size = sizeOf(node->left) + sizeOf(node->right) + 1;
        return node;
    }

    static Node* minNode(Node* node) {
        while (node->left) node = node->left.get();
        return node;
    }

    static std::unique_ptr<Node> remove(std::unique_ptr<Node> node, int score, const std::string& id) {
        if (!node) return nullptr;

        if (lessKey(score, id, node->score, node->id)) {
            node->left = remove(std::move(node->left), score, id);
        } else if (lessKey(node->score, node->id, score, id)) {
            node->right = remove(std::move(node->right), score, id);
        } else {
            if (!node->left) return std::move(node->right);
            if (!node->right) return std::move(node->left);

            Node* succ = minNode(node->right.get());
            node->score = succ->score;
            node->id = succ->id;
            node->right = remove(std::move(node->right), succ->score, succ->id);
        }
        node->size = sizeOf(node->left) + sizeOf(node->right) + 1;
        return node;
    }

    static std::optional<std::string> findKthLargest(const Node* node, int k) {
        if (!node || k <= 0 || k > node->size) return std::nullopt;

        int rightSize = sizeOf(node->right);
        if (k == rightSize + 1) return node->id;
        if (k <= rightSize) return findKthLargest(node->right.get(), k);
        return findKthLargest(node->left.get(), k - rightSize - 1);
    }

public:
    void updateScore(const std::string& id, int newScore) {
        auto it = scores.find(id);
        if (it != scores.end()) {
            root = remove(std::move(root), it->second, id);
        }
        scores[id] = newScore;
        root = insert(std::move(root), newScore, id);
    }

    std::optional<std::string> getStreamerAtRank(int k) const {
        return findKthLargest(root.get(), k);
    }
};
```

```python
from typing import Optional

class _Node:
    __slots__ = ("score", "id", "left", "right", "size")

    def __init__(self, score: int, streamer_id: str) -> None:
        self.score = score
        self.id = streamer_id
        self.left: Optional["_Node"] = None
        self.right: Optional["_Node"] = None
        self.size = 1

class LeaderboardOrderedStatisticsTree:
    def __init__(self) -> None:
        self._scores: dict[str, int] = {}
        self._root: Optional[_Node] = None

    def update_score(self, streamer_id: str, new_score: int) -> None:
        old_score = self._scores.get(streamer_id)
        if old_score is not None:
            self._root = self._delete(self._root, old_score, streamer_id)
        self._scores[streamer_id] = new_score
        self._root = self._insert(self._root, new_score, streamer_id)

    def get_streamer_at_rank(self, k: int) -> Optional[str]:
        return self._find_kth_largest(self._root, k)

    @staticmethod
    def _size(node: Optional[_Node]) -> int:
        return node.size if node is not None else 0

    def _insert(self, node: Optional[_Node], score: int, streamer_id: str) -> _Node:
        if node is None:
            return _Node(score, streamer_id)

        if (score, streamer_id) < (node.score, node.id):
            node.left = self._insert(node.left, score, streamer_id)
        else:
            node.right = self._insert(node.right, score, streamer_id)

        node.size = self._size(node.left) + self._size(node.right) + 1
        return node

    def _delete(self, node: Optional[_Node], score: int, streamer_id: str) -> Optional[_Node]:
        if node is None:
            return None

        target = (score, streamer_id)
        current = (node.score, node.id)
        if target < current:
            node.left = self._delete(node.left, score, streamer_id)
        elif target > current:
            node.right = self._delete(node.right, score, streamer_id)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left
            succ = node.right

            while succ.left is not None:
                succ = succ.left
            node.score, node.id = succ.score, succ.id
            node.right = self._delete(node.right, succ.score, succ.id)

        node.size = self._size(node.left) + self._size(node.right) + 1
        return node

    def _find_kth_largest(self, node: Optional[_Node], k: int) -> Optional[str]:
        if node is None or k <= 0 or k > node.size:
            return None

        right_size = self._size(node.right)
        if k == right_size + 1:
            return node.id
        if k <= right_size:
            return self._find_kth_largest(node.right, k)

        return self._find_kth_largest(node.left, k - right_size - 1)
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::cmp::Ordering;
use std::collections::HashMap;

type NodeIndex = usize;

struct Node {
    score: i32,
    id: String,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    size: usize,
}

pub struct LeaderboardOrderStatisticTree {
    scores: HashMap<String, i32>,
    nodes: Vec<Node>,
    root: Option<NodeIndex>,
}

impl LeaderboardOrderStatisticTree {
    pub fn new() -> Self {
        Self {
            scores: HashMap::new(),
            nodes: Vec::new(),
            root: None,
        }
    }

    pub fn update_score(&mut self, id: String, new_score: i32) {
        if let Some(&old_score) = self.scores.get(&id) {
            self.root = self.delete(self.root, old_score, &id);
        }

        self.scores.insert(id.clone(), new_score);
        self.root = Some(self.insert(self.root, new_score, id));
    }

    pub fn get_streamer_at_rank(&self, k: usize) -> Option<&str> {
        self.find_kth_largest(self.root, k)
    }

    fn subtree_size(&self, node: Option<NodeIndex>) -> usize {
        node.map_or(0, |idx| self.nodes[idx].size)
    }

    fn refresh_size(&mut self, idx: NodeIndex) {
        let left_sz = self.subtree_size(self.nodes[idx].left);
        let right_sz = self.subtree_size(self.nodes[idx].right);
        self.nodes[idx].size = left_sz + right_sz + 1;
    }

    fn cmp_key(score_a: i32, id_a: &str, score_b: i32, id_b: &str) -> Ordering {
        score_a.cmp(&score_b).then_with(|| id_a.cmp(id_b))
    }

    fn insert(&mut self, node: Option<NodeIndex>, score: i32, id: String) -> NodeIndex {
        let Some(idx) = node else {
            let new_idx = self.nodes.len();
            self.nodes.push(Node {
                score,
                id,
                left: None,
                right: None,
                size: 1,
            });
            return new_idx;
        };

        let go_left = Self::cmp_key(score, &id, self.nodes[idx].score, &self.nodes[idx].id)
            == Ordering::Less;

        if go_left {
            let left = self.insert(self.nodes[idx].left, score, id);
            self.nodes[idx].left = Some(left);
        } else {
            let right = self.insert(self.nodes[idx].right, score, id);
            self.nodes[idx].right = Some(right);
        }

        self.refresh_size(idx);
        idx
    }

    fn min_index(&self, mut idx: NodeIndex) -> NodeIndex {
        while let Some(left) = self.nodes[idx].left {
            idx = left;
        }

        idx
    }

    fn delete(&mut self, node: Option<NodeIndex>, score: i32, id: &str) -> Option<NodeIndex> {
        let idx = node?;

        match Self::cmp_key(score, id, self.nodes[idx].score, &self.nodes[idx].id) {
            Ordering::Less => {
                let left = self.delete(self.nodes[idx].left, score, id);
                self.nodes[idx].left = left;
                self.refresh_size(idx);
                Some(idx)
            }
            Ordering::Greater => {
                let right = self.delete(self.nodes[idx].right, score, id);
                self.nodes[idx].right = right;
                self.refresh_size(idx);
                Some(idx)
            }
            Ordering::Equal => {
                let Some(right_idx) = self.nodes[idx].right else {
                    return self.nodes[idx].left;
                };
                if self.nodes[idx].left.is_none() {
                    return Some(right_idx);
                }

                let succ_idx = self.min_index(right_idx);
                let succ_score = self.nodes[succ_idx].score;
                let succ_id = self.nodes[succ_idx].id.clone();

                self.nodes[idx].score = succ_score;
                self.nodes[idx].id = succ_id.clone();
                let new_right = self.delete(Some(right_idx), succ_score, &succ_id);
                self.nodes[idx].right = new_right;
                self.refresh_size(idx);
                Some(idx)
            }
        }
    }

    fn find_kth_largest(&self, node: Option<NodeIndex>, k: usize) -> Option<&str> {
        let idx = node?;
        if k == 0 || k > self.nodes[idx].size {
            return None;
        }

        let right_size = self.subtree_size(self.nodes[idx].right);
        if k == right_size + 1 {
            return Some(&self.nodes[idx].id);
        }
        if k <= right_size {
            return self.find_kth_largest(self.nodes[idx].right, k);
        }

        self.find_kth_largest(self.nodes[idx].left, k - right_size - 1)
    }
}
```

## Dry Run

**Operations:** `updateScore("carol", 650)`, `updateScore("alice", 500)`, `updateScore("bob", 800)`, `getStreamerAtRank(2)`, `getStreamerAtRank(3)`

```
Tree state:
          (carol: 650, size=3)
           /                \
  (alice: 500, size=1)   (bob: 800, size=1)

getStreamerAtRank(2):
  at carol (650): rightSize = 1. k == rightSize + 1 (2 == 2) -> return "carol"

getStreamerAtRank(3):
  at carol (650): rightSize = 1. k (3) > 2 -> descend left with k' = 3 - 1 - 1 = 1
  at alice (500): rightSize = 0. k' == 0 + 1 (1 == 1) -> return "alice"
```

## Complexity

**Time.** Let $n$ denote the number of active streamers and $h$ denote the height of the BST ($h = O(\log n)$ when balanced by AVL or Red-Black rotations, and $h = O(n)$ in the worst case for an unbalanced BST):

- `updateScore(id, newScore)`: one $O(1)$ expected hash-map lookup plus one deletion and one insertion along root-to-leaf paths:
  $$
  T_{\text{update}}(n) = O(h)
  $$
- `getStreamerAtRank(k)`: descends a single root-to-leaf path using `right.size`:
  $$
  T_{\text{rank}}(n) = O(h)
  $$

**Space.** Both the hash map and the tree store one entry per active streamer:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **Streamer Leaderboard (Ordered Scores)** ([Streamer Leaderboard](streamer-leaderboard.md)): uses a `TreeMap<Int, Set<String>>` for top-$k$ retrieval without custom tree augmentation.
- **Reverse Rank Query (`getRankOfStreamer(id)`):** look up `score = scores[id]` and descend from the root, adding `right.size + 1` whenever stepping into a left child, answering the exact 1-indexed rank of any streamer in $O(h)$ time.
- **Self-Balancing Order Statistic Tree:** combining the `size` field with an AVL tree, Red-Black tree, Treap, or Skip List (with span lengths on forward pointers, as in Redis Sorted Sets `ZSET`) guarantees $O(\log n)$ worst-case updates and rank queries under adversarial workloads.
