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
    pub fn average_of_subtree(&self, root: Option<NodeIndex>) -> i32 {
        let mut count = 0;
        self.dfs(root, &mut count);
        count
    }

    fn dfs(&self, node: Option<NodeIndex>, count: &mut i32) -> (i32, i32) {
        let Some(idx) = node else {
            return (0, 0);
        };

        let n = &self.nodes[idx];
        let (ls, lc) = self.dfs(n.left, count);
        let (rs, rc) = self.dfs(n.right, count);

        let sum = n.val + ls + rs;
        let size = 1 + lc + rc;

        if n.val == sum / size {
            *count += 1;
        }
        (sum, size)
    }
}
