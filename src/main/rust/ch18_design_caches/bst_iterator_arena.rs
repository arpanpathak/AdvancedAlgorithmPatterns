// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct TreeNode {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct BSTIterator<'a> {
    nodes: &'a [TreeNode],
    stack: Vec<NodeIndex>,
}

impl<'a> BSTIterator<'a> {
    fn new(nodes: &'a [TreeNode], root: Option<NodeIndex>) -> Self {
        let mut it = Self { nodes, stack: Vec::new() };
        it.push_left(root);
        it
    }

    fn push_left(&mut self, mut node: Option<NodeIndex>) {
        while let Some(idx) = node {
            self.stack.push(idx);
            node = self.nodes[idx].left;
        }
    }

    fn next(&mut self) -> i32 {
        let idx = self.stack.pop().expect("next called on exhausted iterator");
        self.push_left(self.nodes[idx].right);
        self.nodes[idx].val
    }

    fn has_next(&self) -> bool {
        !self.stack.is_empty()
    }
}
