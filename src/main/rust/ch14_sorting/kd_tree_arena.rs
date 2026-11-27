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
