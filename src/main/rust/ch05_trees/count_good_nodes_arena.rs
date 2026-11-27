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
    pub fn good_nodes(&self, root: Option<NodeIndex>) -> i32 {
        self.dfs(root, i32::MIN)
    }

    fn dfs(&self, node: Option<NodeIndex>, max_so_far: i32) -> i32 {
        let Some(idx) = node else {
            return 0;
        };

        let n = &self.nodes[idx];
        let new_max = max_so_far.max(n.val);
        let good = i32::from(n.val >= max_so_far);

        good + self.dfs(n.left, new_max) + self.dfs(n.right, new_max)
    }
}
