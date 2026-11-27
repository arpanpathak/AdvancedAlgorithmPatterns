// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

pub struct Node {
    pub val: i32,
    pub left: Option<NodeIndex>,
    pub right: Option<NodeIndex>,
}

pub fn diameter_of_binary_tree(nodes: &[Node], root: Option<NodeIndex>) -> i32 {
    fn height(nodes: &[Node], idx: Option<NodeIndex>, max_diameter: &mut i32) -> i32 {
        let Some(i) = idx else {
            return -1; // edge-based height: null = -1
        };

        let left = height(nodes, nodes[i].left, max_diameter);
        let right = height(nodes, nodes[i].right, max_diameter);

        *max_diameter = (*max_diameter).max(2 + left + right);
        1 + left.max(right)
    }

    let mut max_diameter = 0;
    height(nodes, root, &mut max_diameter);
    max_diameter
}
