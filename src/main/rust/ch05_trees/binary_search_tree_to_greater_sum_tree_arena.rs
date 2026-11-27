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
    /// Transforms the BST rooted at `root` into a greater-sum tree in place.
    pub fn bst_to_gst(&mut self, root: Option<NodeIndex>) {
        let mut running_sum = 0;
        self.reverse_inorder(root, &mut running_sum);
    }

    fn reverse_inorder(&mut self, node: Option<NodeIndex>, running_sum: &mut i32) {
        let Some(idx) = node else { return };

        let right = self.nodes[idx].right;
        let left = self.nodes[idx].left;

        self.reverse_inorder(right, running_sum);
        *running_sum += self.nodes[idx].val;
        self.nodes[idx].val = *running_sum;
        self.reverse_inorder(left, running_sum);
    }
}
