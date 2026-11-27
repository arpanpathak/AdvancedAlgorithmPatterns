// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn leaf_similar(
    nodes1: &[Node],
    root1: Option<NodeIndex>,
    nodes2: &[Node],
    root2: Option<NodeIndex>,
) -> bool {
    fn collect(nodes: &[Node], idx: Option<NodeIndex>, out: &mut Vec<i32>) {
        let Some(i) = idx else {
            return;
        };

        let node = &nodes[i];
        if node.left.is_none() && node.right.is_none() {
            out.push(node.val);
            return;
        }
        collect(nodes, node.left, out);
        collect(nodes, node.right, out);
    }

    let (mut a, mut b) = (Vec::new(), Vec::new());
    collect(nodes1, root1, &mut a);
    collect(nodes2, root2, &mut b);
    a == b
}
