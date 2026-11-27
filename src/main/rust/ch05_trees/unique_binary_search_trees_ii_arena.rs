// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32, left: Option<NodeIndex>, right: Option<NodeIndex>) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, left, right });
        idx
    }

    pub fn generate_trees(&mut self, n: i32) -> Vec<Option<NodeIndex>> {
        if n == 0 {
            return Vec::new();
        }

        self.construct(1, n)
    }

    fn construct(&mut self, start: i32, end: i32) -> Vec<Option<NodeIndex>> {
        if start > end {
            return vec![None];
        }

        let mut result = Vec::new();

        for root in start..=end {
            let left_trees = self.construct(start, root - 1);
            let right_trees = self.construct(root + 1, end);

            for &left in &left_trees {
                for &right in &right_trees {
                    let idx = self.alloc(root, left, right);
                    result.push(Some(idx));
                }
            }
        }

        result
    }
}
