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
    pub fn sum_numbers(&self, root: Option<NodeIndex>) -> i32 {
        self.dfs(root, 0)
    }

    fn dfs(&self, node: Option<NodeIndex>, so_far: i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let next = so_far * 10 + n.val;

        if n.left.is_none() && n.right.is_none() {
            return next;
        }
        self.dfs(n.left, next) + self.dfs(n.right, next)
    }
}
