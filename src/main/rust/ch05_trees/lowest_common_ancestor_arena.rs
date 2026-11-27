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
    fn lowest_common_ancestor(
        &self,
        root: Option<NodeIndex>,
        p: NodeIndex,
        q: NodeIndex,
    ) -> Option<NodeIndex> {
        let idx = root?;
        if idx == p || idx == q {
            return Some(idx);
        }

        let left = self.lowest_common_ancestor(self.nodes[idx].left, p, q);
        let right = self.lowest_common_ancestor(self.nodes[idx].right, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(idx),
            (Some(l), None) => Some(l),
            (None, Some(r)) => Some(r),
            (None, None) => None,
        }
    }
}
