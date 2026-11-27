// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn inorder_successor(
    nodes: &[Node],
    root: Option<NodeIndex>,
    target: NodeIndex,
) -> Option<NodeIndex> {
    let target_val = nodes[target].val;
    let mut current = root;
    let mut successor = None;

    while let Some(idx) = current {
        if target_val < nodes[idx].val {
            successor = Some(idx);
            current = nodes[idx].left;
        } else {
            current = nodes[idx].right;
        }
    }

    successor
}
