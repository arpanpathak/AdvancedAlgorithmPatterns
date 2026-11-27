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
    /// Converts the BST rooted at `root` in place into a sorted circular doubly-linked list.
    /// Returns the index of the head (minimum-value node).
    fn tree_to_doubly_list(&mut self, root: Option<NodeIndex>) -> Option<NodeIndex> {
        root?;
        let mut first: Option<NodeIndex> = None;
        let mut last: Option<NodeIndex> = None;

        self.dfs(root, &mut first, &mut last);

        if let (Some(f), Some(l)) = (first, last) {
            self.nodes[f].left = Some(l);
            self.nodes[l].right = Some(f);
        }

        first
    }

    fn dfs(
        &mut self,
        node: Option<NodeIndex>,
        first: &mut Option<NodeIndex>,
        last: &mut Option<NodeIndex>,
    ) {
        let Some(idx) = node else { return };
        let left = self.nodes[idx].left;
        let right = self.nodes[idx].right;

        self.dfs(left, first, last);

        if let Some(prev) = *last {
            self.nodes[prev].right = Some(idx);
            self.nodes[idx].left = Some(prev);
        } else {
            *first = Some(idx);
        }
        *last = Some(idx);

        self.dfs(right, first, last);
    }
}
