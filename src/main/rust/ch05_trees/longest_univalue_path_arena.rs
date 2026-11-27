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
    fn longest_univalue_path(&self, root: Option<NodeIndex>) -> i32 {
        let mut best = 0;
        self.dfs(root, &mut best);
        best
    }

    fn dfs(&self, node: Option<NodeIndex>, best: &mut i32) -> i32 {
        let Some(idx) = node else { return 0; };
        let current = &self.nodes[idx];

        let left = self.dfs(current.left, best);
        let right = self.dfs(current.right, best);

        let left_chain = match current.left {
            Some(l) if self.nodes[l].val == current.val => left + 1,
            _ => 0,
        };
        let right_chain = match current.right {
            Some(r) if self.nodes[r].val == current.val => right + 1,
            _ => 0,
        };

        *best = (*best).max(left_chain + right_chain);
        left_chain.max(right_chain)
    }
}
