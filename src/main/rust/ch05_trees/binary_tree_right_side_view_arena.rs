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
    pub fn right_side_view(&self, root: Option<NodeIndex>) -> Vec<i32> {
        let mut right_side = Vec::new();
        self.dfs(root, 0, &mut right_side);
        right_side
    }

    fn dfs(&self, node: Option<NodeIndex>, level: usize, right_side: &mut Vec<i32>) {
        let Some(idx) = node else {
            return;
        };

        let n = &self.nodes[idx];
        if level == right_side.len() {
            right_side.push(n.val);
        }

        self.dfs(n.right, level + 1, right_side);
        self.dfs(n.left, level + 1, right_side);
    }
}
