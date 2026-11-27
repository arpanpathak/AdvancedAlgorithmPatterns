// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn rob(nodes: &[Node], root: Option<NodeIndex>) -> i32 {
    fn dfs(nodes: &[Node], idx: Option<NodeIndex>) -> (i32, i32) {
        let Some(i) = idx else {
            return (0, 0);
        };

        let left = dfs(nodes, nodes[i].left);
        let right = dfs(nodes, nodes[i].right);

        let rob_here = nodes[i].val + left.1 + right.1;
        let skip_here = left.0.max(left.1) + right.0.max(right.1);
        (rob_here, skip_here)
    }

    let (rob_root, skip_root) = dfs(nodes, root);
    rob_root.max(skip_root)
}
