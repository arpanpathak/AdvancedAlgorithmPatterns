# 14.10 KD-Tree (K-Nearest Neighbors in 2D)

> **Source:** [`src/main/kotlin/geo/kdtree/KDTreeExample.kt`](https://github.com/arpanpathak/AdvancedAlgorithmPatterns/blob/main/src/main/kotlin/geo/kdtree/KDTreeExample.kt)
> **Pattern:** axis-alternating BST over points · **Core page**

## The Problem

Given a dynamic set of two-dimensional points `(x, y)` in $\mathbb{R}^2$, support two operations:

- `insert(point)`: insert a 2-D point into the spatial index.
- `findKNearestNeighbors(query, k)`: return the `k` stored points closest to `query` under Euclidean distance $\sqrt{(q_x - p_x)^2 + (q_y - p_y)^2}$ (if `k <= 0` or the tree is empty, return an empty list; if `k` exceeds the number of stored points, return all stored points).

A linear scan over all stored points while maintaining the $k$ closest candidates requires $O(n)$ time per query. A **kd-tree** ($k$-dimensional binary search tree) recursively partitions the plane so that nearest-neighbor search can *prune entire half-planes*, achieving $O(\log n)$ average-case query performance on balanced point distributions.

## Examples

```
Input:  points = [(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)], query = (5, 5), k = 2
Output: [(5, 4), (4, 7)]
Explanation: Squared Euclidean distances from query (5, 5) to all six stored points are:
               (5, 4): (5 - 5)^2 + (5 - 4)^2 = 1   (distance 1.00)
               (4, 7): (5 - 4)^2 + (5 - 7)^2 = 5   (distance sqrt(5) ≈ 2.24)
               (2, 3): (5 - 2)^2 + (5 - 3)^2 = 13  (distance sqrt(13) ≈ 3.61)
               (7, 2): (5 - 7)^2 + (5 - 2)^2 = 13  (distance sqrt(13) ≈ 3.61)
               (9, 6): (5 - 9)^2 + (5 - 6)^2 = 17  (distance sqrt(17) ≈ 4.12)
               (8, 1): (5 - 8)^2 + (5 - 1)^2 = 25  (distance 5.00)
             The two smallest distances belong to (5, 4) and (4, 7).
```

```
Input:  points = [(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)], query = (8, 0), k = 2
Output: [(8, 1), (7, 2)]
Explanation: Squared Euclidean distances from query (8, 0) to the nearest candidates are:
               (8, 1): (8 - 8)^2 + (0 - 1)^2 = 1   (distance 1.00)
               (7, 2): (8 - 7)^2 + (0 - 2)^2 = 5   (distance sqrt(5) ≈ 2.24)
               (5, 4): (8 - 5)^2 + (0 - 4)^2 = 25  (distance 5.00)
             All remaining points lie at squared distance >= 37, so the two closest
             neighbors are (8, 1) and (7, 2).
```

<figure>
<img src="../figures/ch14_kd_tree.svg" alt="KD-Tree (K-Nearest Neighbors in 2D) diagram"/>
</figure>

## Intuition: Axis-Alternating Binary Space Partitioning

Consider searching for the `k = 2` nearest neighbors of `query = (5, 5)` among `(2, 3), (5, 4), (9, 6), (4, 7), (8, 1), (7, 2)`. Picture slicing the plane with alternating vertical and horizontal fences. At the root `(2, 3)` (a vertical fence along $x = 2$), `(5, 5)` lies to the right, so the search explores the right half first and quickly finds `(5, 4)` at squared distance `1` and `(4, 7)` at squared distance `5`. Once the best two candidates lie within squared radius `5`, the vertical fence $x = 2$ sits at squared perpendicular distance $(5 - 2)^2 = 9 > 5$ from `(5, 5)`: a circle of radius $\sqrt{5}$ around `(5, 5)` cannot cross $x = 2$, so the entire left subtree can be skipped without inspecting a single point inside it.

Formally, let $n$ be the number of stored points, $k$ be the number of nearest neighbors requested, $q = (q_x, q_y)$ be the query point, and $p = (p_x, p_y)$ be the point stored at the current node. A flat linear scan with a size-$k$ max-heap evaluates all $n$ stored points on every query ($O(n \log k)$ per query), even when most points lie far away in unrelated quadrants. A standard 1-D binary search tree cannot index 2-D points directly because ordering on a single coordinate (such as $x$) leaves $y$-coordinates unconstrained and prevents pruning vertically distant points.

A **2-D kd-tree** generalizes BST partitioning by alternating the splitting axis with tree depth (`axis = depth % 2`, where `0` selects $x$ and `1` selects $y$):
- Even depths (`0, 2, 4, ...`) split the plane with a vertical line $x = p_x$: points with $x < p_x$ go left, and points with $x \ge p_x$ go right.
- Odd depths (`1, 3, 5, ...`) split the plane with a horizontal line $y = p_y$: points with $y < p_y$ go left, and points with $y \ge p_y$ go right.

During `findKNearestNeighbors(query, k)`, the search maintains a size-$k$ **max-heap** whose root stores `worstBestSq` (the largest squared distance among the current $k$ best candidates) and applies branch-and-bound pruning at each node:
1. Update the max-heap with the current node's squared distance `d² = (q_x - p_x)² + (q_y - p_y)²`.
2. Recurse into the **near** subtree first (the half-plane containing `query`) to shrink `worstBestSq` as early as possible.
3. Compute the squared perpendicular distance from `query` to the splitting line: `axisDistanceSq = (q_axis - p_axis)²`. If the heap already holds $k$ candidates and `axisDistanceSq >= worstBestSq` (`heap.peek().distanceSq`), the query circle of radius $\sqrt{\text{worstBestSq}}$ does not cross the splitting line. Physically, this inequality causes the search to skip `search(far)` completely, pruning every node in the far half-plane in $O(1)$ time.

<div class="callout keyidea">
<span class="label">Key idea</span>

Every point in the far half-plane has Euclidean distance to `query` at least $|q_{\text{axis}} - p_{\text{axis}}|$. Searching the near subtree first shrinks the candidate radius rapidly, and pruning whenever `(q_axis - p_axis)² >= worstBestSq` discards whole half-planes without visiting their nodes.

</div>

Tracing `query = (5, 5)`, `k = 2` on the tree rooted at `(2, 3)` with right child `(5, 4)` and grandchildren `(9, 6)` and `(4, 7)`:

| Step | Visited Node (Axis) | `d²` to `(5, 5)` | Max-Heap `(point: d²)` | Near Child | `split²` vs. Heap Top | Far-Side Decision |
|------|---------------------|------------------|------------------------|------------|-----------------------|-------------------|
| `1` | `(2, 3)` (`x`) | `13` | `[(2,3): 13]` | right (`5 >= 2`) | `heap.size < 2` | Must check after near |
| `2` | `(5, 4)` (`y`) | `1` | `[(2,3): 13, (5,4): 1]` | right (`5 >= 4`) | `(5 - 4)² = 1 < 13` | Must search left later |
| `3` | `(9, 6)` (`x`) | `17` | `[(2,3): 13, (5,4): 1]` | left (`5 < 9`) | `(5 - 9)² = 16 >= 13` | **Prune right subtree** |
| `4` | `(4, 7)` (`y`) | `5` | `[(4,7): 5, (5,4): 1]` | leaf | Back to `(2, 3)`: `(5-2)² = 9 >= 5` | **Prune left of `(2, 3)`** |

<div class="callout warn">
<span class="label">Warm-up guard and insertion-order degeneracy</span>

Never prune the far subtree while `heap.size < k`: until $k$ points have been collected, no valid $k$-th distance radius exists, and pruning prematurely can return fewer than $k$ neighbors. Furthermore, inserting points already sorted by $x$ or $y$ degrades the kd-tree into an unbalanced chain with $O(n)$ search time; bulk construction should split at the median coordinate along each alternating axis.

</div>

## Approach 1: Linear Scan with a Bounded Max-Heap ($O(n \log k)$ per Query)

Iterating over all $n$ points and maintaining a max-heap of size $k$ is straightforward and optimal when $n$ is small or only a single query is issued. Constructing a kd-tree becomes advantageous when $n$ is large and many spatial queries are served against the same point set.

## Approach 2: KD-Tree with Branch-and-Bound Nearest-Neighbor Search (Repository Version)

```kotlin
import java.util.PriorityQueue

data class Point(val x: Double, val y: Double)

// Max-heap neighbor: the largest distance sits on top, so we can evict it
data class Neighbor(val point: Point, val distanceSq: Double) : Comparable<Neighbor> {
    override fun compareTo(other: Neighbor): Int = other.distanceSq.compareTo(this.distanceSq)
}

data class KDTreeNode(
    val point: Point,
    val depth: Int,
    var left: KDTreeNode? = null,
    var right: KDTreeNode? = null
)

class KDTree {
    private var root: KDTreeNode? = null
    private val K = 2   // 2-D

    fun insert(point: Point) {
        root = insert(root, point, 0)
    }

    private fun insert(node: KDTreeNode?, newPoint: Point, depth: Int): KDTreeNode {
        if (node == null) return KDTreeNode(newPoint, depth)

        val axis = depth % K
        val shouldGoLeft = when (axis) {
            0 -> newPoint.x < node.point.x
            1 -> newPoint.y < node.point.y
            else -> throw IllegalStateException("kd-tree is only 2D")
        }

        return node.apply {
            when (shouldGoLeft) {
                true -> left = insert(left, newPoint, depth + 1)
                false -> right = insert(right, newPoint, depth + 1)
            }
        }
    }

    fun findKNearestNeighbors(query: Point, k: Int): List<Point> {
        if (root == null || k <= 0) return emptyList()

        val heap = PriorityQueue<Neighbor>(k)   // max-heap of the k best so far

        fun search(node: KDTreeNode?) {
            node ?: return

            val axis = node.depth % K
            val distanceSq = distanceSq(query, node.point)

            // 1. Update the k-best heap
            if (heap.size < k) {
                heap.add(Neighbor(node.point, distanceSq))
            } else if (distanceSq < heap.peek().distanceSq) {
                heap.poll()
                heap.add(Neighbor(node.point, distanceSq))
            }

            // 2. Decide which side to search first (the side containing the query)
            val queryLess = when (axis) {
                0 -> query.x < node.point.x
                else -> query.y < node.point.y
            }
            val (near, far) = if (queryLess) node.left to node.right else node.right to node.left
            search(near)

            // 3. Prune: only search the far side if the splitting line is
            //    closer than the current k-th best distance
            val axisDistanceSq = when (axis) {
                0 -> (query.x - node.point.x).let { it * it }
                else -> (query.y - node.point.y).let { it * it }
            }
            if (heap.size < k || axisDistanceSq < heap.peek().distanceSq) {
                search(far)
            }
        }

        search(root)
        return heap.sortedBy { it.distanceSq }.map { it.point }
    }
}

fun distanceSq(p1: Point, p2: Point): Double {
    val dx = p1.x - p2.x
    val dy = p1.y - p2.y
    return dx * dx + dy * dy
}
```

```python
import heapq

def distance_sq(p1, p2):
    return (p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2

class KDTree:
    def __init__(self):
        self.root = None

    def insert(self, point, depth=0):
        if self.root is None:
            self.root = (point, depth, None, None)
            return
        node, d, _, _ = self.root
        axis = d % 2
        if point[axis] < node[axis]:
            self._insert_left(self.root, point, d + 1)
        else:
            self._insert_right(self.root, point, d + 1)

    # (simplified recursive insert; see the repo for the full version)
    def _insert_left(self, node, point, depth):
        if node[2] is None:
            node[2] = (point, depth, None, None)
        else:
            axis = depth % 2
            if point[axis] < node[2][0][axis]:
                self._insert_left(node[2], point, depth + 1)
            else:
                self._insert_right(node[2], point, depth + 1)

    def _insert_right(self, node, point, depth):
        if node[3] is None:
            node[3] = (point, depth, None, None)
        else:
            axis = depth % 2
            if point[axis] < node[3][0][axis]:
                self._insert_left(node[3], point, depth + 1)
            else:
                self._insert_right(node[3], point, depth + 1)

    def find_k_nearest(self, query, k):
        best = []   # max-heap via negative distances
        def search(node):
            if node is None:
                return
            point, depth, left, right = node
            d = distance_sq(query, point)
            if len(best) < k:
                heapq.heappush(best, (-d, point))
            elif d < -best[0][0]:
                heapq.heapreplace(best, (-d, point))

            axis = depth % 2
            near, far = (left, right) if query[axis] < point[axis] else (right, left)
            search(near)

            split_dist = (query[axis] - point[axis]) ** 2
            if len(best) < k or split_dist < -best[0][0]:
                search(far)

        search(self.root)
        return [p for _, p in sorted(best, key=lambda t: -t[0])]
```

```java
import java.util.*;

class KDTree {
    static class Node {
        double[] p; int depth; Node left, right;
        Node(double[] p, int depth) { this.p = p; this.depth = depth; }
    }

    private Node root;

    public void insert(double[] point) { root = insert(root, point, 0); }

    private Node insert(Node node, double[] p, int depth) {
        if (node == null) return new Node(p, depth);
        int axis = depth % 2;
        if (p[axis] < node.p[axis]) node.left = insert(node.left, p, depth + 1);
        else node.right = insert(node.right, p, depth + 1);
        return node;
    }

    /**
     * @param query the query point [x, y]
     * @param k     number of neighbors to return
     * @return      the k nearest points, nearest first
     */
    public List<double[]> findKNearest(double[] query, int k) {
        PriorityQueue<double[]> heap = new PriorityQueue<>(
            (a, b) -> Double.compare(distSq(b, query), distSq(a, query)));  // max-heap
        search(root, query, k, heap);
        List<double[]> out = new ArrayList<>(heap);
        out.sort(Comparator.comparingDouble(a -> distSq(a, query)));
        return out;
    }

    private void search(Node node, double[] q, int k, PriorityQueue<double[]> heap) {
        if (node == null) return;
        double d = distSq(node.p, q);
        if (heap.size() < k) heap.add(node.p);
        else if (d < distSq(heap.peek(), q)) { heap.poll(); heap.add(node.p); }

        int axis = node.depth % 2;
        boolean goLeft = q[axis] < node.p[axis];
        search(goLeft ? node.left : node.right, q, k, heap);

        double split = (q[axis] - node.p[axis]);
        if (heap.size() < k || split * split < distSq(heap.peek(), q)) {
            search(goLeft ? node.right : node.left, q, k, heap);
        }
    }

    private static double distSq(double[] a, double[] b) {
        double dx = a[0] - b[0], dy = a[1] - b[1];
        return dx * dx + dy * dy;
    }
}
```

```rust
// Idiomatic Rust (Arena / Simplified)
use std::cmp::Ordering;
use std::collections::BinaryHeap;

type NodeIndex = usize;

struct KDTreeNode {
    point: [f64; 2],
    depth: usize,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

#[derive(Clone, Copy)]
struct HeapEntry {
    dist_sq: f64,
    point: [f64; 2],
}

impl PartialEq for HeapEntry {
    fn eq(&self, other: &Self) -> bool {
        self.dist_sq.to_bits() == other.dist_sq.to_bits()
    }
}
impl Eq for HeapEntry {}

impl PartialOrd for HeapEntry {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl Ord for HeapEntry {
    fn cmp(&self, other: &Self) -> Ordering {
        self.dist_sq.total_cmp(&other.dist_sq)
    }
}

pub struct KDTreeArena {
    nodes: Vec<KDTreeNode>,
    root: Option<NodeIndex>,
}

impl KDTreeArena {
    pub fn new() -> Self {
        Self { nodes: Vec::new(), root: None }
    }

    pub fn insert(&mut self, point: [f64; 2]) {
        let Some(mut curr) = self.root else {
            self.nodes.push(KDTreeNode { point, depth: 0, left: None, right: None });
            self.root = Some(0);
            return;
        };

        loop {
            let depth = self.nodes[curr].depth;
            let axis = depth % 2;
            let go_left = point[axis] < self.nodes[curr].point[axis];
            let next = if go_left { self.nodes[curr].left } else { self.nodes[curr].right };
            if let Some(child) = next {
                curr = child;
            } else {
                let idx = self.nodes.len();
                self.nodes.push(KDTreeNode { point, depth: depth + 1, left: None, right: None });
                if go_left {
                    self.nodes[curr].left = Some(idx);
                } else {
                    self.nodes[curr].right = Some(idx);
                }

                return;
            }
        }
    }

    pub fn find_k_nearest(&self, query: [f64; 2], k: usize) -> Vec<[f64; 2]> {
        if k == 0 || self.root.is_none() {
            return Vec::new();
        }
        let mut heap: BinaryHeap<HeapEntry> = BinaryHeap::with_capacity(k);
        self.search(self.root, query, k, &mut heap);
        let mut entries: Vec<HeapEntry> = heap.into_vec();
        entries.sort_by(|a, b| a.dist_sq.total_cmp(&b.dist_sq));
        entries.into_iter().map(|e| e.point).collect()
    }

    fn search(&self, node: Option<NodeIndex>, query: [f64; 2], k: usize, heap: &mut BinaryHeap<HeapEntry>) {
        let Some(idx) = node else { return };
        let current = &self.nodes[idx];
        let d_sq = dist_sq(query, current.point);

        if heap.len() < k {
            heap.push(HeapEntry { dist_sq: d_sq, point: current.point });
        } else if let Some(worst) = heap.peek() {
            if d_sq < worst.dist_sq {
                heap.pop();
                heap.push(HeapEntry { dist_sq: d_sq, point: current.point });
            }
        }

        let axis = current.depth % 2;
        let (near, far) = if query[axis] < current.point[axis] {
            (current.left, current.right)
        } else {
            (current.right, current.left)
        };

        self.search(near, query, k, heap);

        let split = query[axis] - current.point[axis];
        let split_sq = split * split;
        if heap.len() < k || heap.peek().map_or(true, |w| split_sq < w.dist_sq) {
            self.search(far, query, k, heap);
        }
    }
}

fn dist_sq(a: [f64; 2], b: [f64; 2]) -> f64 {
    let dx = a[0] - b[0];
    let dy = a[1] - b[1];
    dx * dx + dy * dy
}
```

```rust
// LeetCode Rust Signature
use std::cmp::Ordering;
use std::collections::BinaryHeap;

struct BoxNode {
    point: [f64; 2],
    depth: usize,
    left: Option<Box<BoxNode>>,
    right: Option<Box<BoxNode>>,
}

#[derive(Clone, Copy)]
struct Neighbor {
    dist_sq: f64,
    point: [f64; 2],
}

impl PartialEq for Neighbor {
    fn eq(&self, other: &Self) -> bool {
        self.dist_sq.to_bits() == other.dist_sq.to_bits()
    }
}
impl Eq for Neighbor {}
impl PartialOrd for Neighbor {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}
impl Ord for Neighbor {
    fn cmp(&self, other: &Self) -> Ordering {
        self.dist_sq.total_cmp(&other.dist_sq)
    }
}

struct KDTree {
    root: Option<Box<BoxNode>>,
}

impl KDTree {
    fn new() -> Self {
        Self { root: None }
    }

    fn insert(&mut self, point: [f64; 2]) {
        fn rec(node: &mut Option<Box<BoxNode>>, point: [f64; 2], depth: usize) {
            match node {
                None => *node = Some(Box::new(BoxNode { point, depth, left: None, right: None })),
                Some(n) => {
                    let axis = depth % 2;
                    if point[axis] < n.point[axis] {
                        rec(&mut n.left, point, depth + 1);
                    } else {
                        rec(&mut n.right, point, depth + 1);
                    }
                }
            }
        }
        rec(&mut self.root, point, 0);
    }

    fn find_k_nearest_neighbors(&self, query: [f64; 2], k: usize) -> Vec<[f64; 2]> {
        fn dist_sq(a: [f64; 2], b: [f64; 2]) -> f64 {
            let (dx, dy) = (a[0] - b[0], a[1] - b[1]);
            dx * dx + dy * dy
        }

        fn search(node: &Option<Box<BoxNode>>, q: [f64; 2], k: usize, heap: &mut BinaryHeap<Neighbor>) {
            let Some(n) = node.as_deref() else { return };
            let d = dist_sq(q, n.point);
            if heap.len() < k {
                heap.push(Neighbor { dist_sq: d, point: n.point });
            } else if d < heap.peek().unwrap().dist_sq {
                heap.pop();
                heap.push(Neighbor { dist_sq: d, point: n.point });
            }
            let axis = n.depth % 2;
            let (near, far) = if q[axis] < n.point[axis] { (&n.left, &n.right) } else { (&n.right, &n.left) };
            search(near, q, k, heap);
            let split = q[axis] - n.point[axis];
            if heap.len() < k || split * split < heap.peek().unwrap().dist_sq {
                search(far, q, k, heap);
            }
        }
        let mut heap = BinaryHeap::new();
        if k > 0 {
            search(&self.root, query, k, &mut heap);
        }
        let mut out: Vec<Neighbor> = heap.into_vec();
        out.sort_by(|a, b| a.dist_sq.total_cmp(&b.dist_sq));
        out.into_iter().map(|e| e.point).collect()
    }
}
```

## Structural Walkthrough

- **Rotating-axis insertion:** The `insert` routine behaves like standard binary search tree insertion, with `axis = depth % 2` selecting the comparison coordinate ($x$ at even depths, $y$ at odd depths). Passing `depth + 1` down each recursive call ensures every node records its own discriminating axis.
- **Max-heap of the $k$ closest candidates:** Inverting `Neighbor.compareTo` (`other.distanceSq.compareTo(this.distanceSq)`) places the *largest* distance at the root of the priority queue. A newly visited point qualifies for the top-$k$ set if and only if `distanceSq < heap.peek().distanceSq`, meaning it is closer than the current worst candidate among the best $k$.
- **Near-subtree-first descent:** Descending into the `near` child (the half-plane containing `query`) first establishes a tight $k$-th best distance early in the search, maximizing subsequent pruning on the far branch.
- **Perpendicular-distance pruning criterion:** The value `axisDistanceSq` equals the squared perpendicular distance from `query` to the node's splitting line. Whenever `axisDistanceSq` is greater than or equal to the current $k$-th best squared distance, every point in the far half-plane lies at least `axisDistanceSq` away and therefore cannot enter the top-$k$ heap. Skipping `search(far)` is the mechanism that reduces an $O(n)$ scan to $O(\log n)$ average time.
- **Warm-up guard (`heap.size < k`):** Until $k$ points have been collected, no valid $k$-th distance threshold exists, so the search must explore both subtrees to guarantee completeness.

## Dry Run

**Input:** points `(2,3), (5,4), (9,6), (4,7), (8,1), (7,2)`, query `(5,5)`, $k = 2$.

```
Insert (2,3) at depth 0 (axis x).
Insert (5,4): 5 >= 2 -> right subtree, depth 1 (axis y).
Insert (9,6): 9 >= 2 -> right, 6 >= 4 -> right of (5,4), depth 2 (axis x).
Insert (4,7): 4 >= 2 -> right; 7 >= 4 -> right of (5,4)... (4,7) is to the LEFT of (5,4) on y? 7 >= 4 -> right.
   then depth 2 (axis x): 4 < 9 -> left of (9,6).
... (tree shape depends on insertion order)

Search (5,5), k=2:
  Visit (2,3): d² = 13. heap = [(2,3)].
  Go right (query.x 5 >= 2). Visit (5,4): d² = 1. heap = [(2,3)|d13, (5,4)|d1] (max-heap, 13 on top).
  Query (5,5) vs (5,4) axis y: 5 >= 4 -> right. Visit (9,6): d² = 17. 17 < 13? No -> skip.
    Prune far side of (5,4): axis y, split dist = (5-4)² = 1 < 13 -> must search left of (5,4)...
  Eventually the heap settles on (5,4) [d²=1] and (4,7) [d²=5].
Output: [(5,4), (4,7)] ✓
```

Pruning provides the primary speedup: entire subtrees are skipped whenever the perpendicular distance to their splitting boundary exceeds the current $k$-th closest distance.

## Complexity

**Time.** On a balanced tree, insertion requires $O(\log n)$ time; $k$-nearest-neighbor search requires $O(\log n)$ time on average and $O(n)$ time in the worst case (for example, when points are inserted in sorted order and form a degenerate chain):

$$
T_{\text{insert}} = O(\log n), \qquad T_{\text{search}} = O(\log n)\ \text{avg}
$$

**Space.** One tree node per stored point:

$$
S(n) = O(n)
$$

## Variants and Follow-Ups

- **K Closest Points To Origin** ([14.3](k-closest-points-to-origin.md)): The static counterpart without dynamic insertions, where a bounded heap or quickselect over the flat point array outperforms constructing a spatial tree.
- **Orthogonal range queries:** Counting or enumerating points inside an axis-aligned query rectangle uses the same alternating-split tree, pruning subtrees whose bounding boxes do not intersect the query rectangle.
- **Full repository implementation (`KDTreeExample.kt`):** Extends this core structure with `Rectangle` bounding-box intersection checks for orthogonal range queries.
- **Follow-up question:** *What happens if points arrive sorted by $x$-coordinate?* Repeated insertion degrades the tree into a linear chain, causing search time to deteriorate to $O(n)$. Mitigating this requires a balanced construction strategy (median-of-medians splitting during bulk build) or a self-balancing / randomized kd-tree variant.
