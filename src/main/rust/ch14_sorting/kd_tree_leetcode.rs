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
