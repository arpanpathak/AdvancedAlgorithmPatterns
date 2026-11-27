// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    parent: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    fn lowest_common_ancestor(&self, p: NodeIndex, q: NodeIndex) -> NodeIndex {
        let mut a = p;
        let mut b = q;

        while a != b {
            a = self.nodes[a].parent.unwrap_or(q);
            b = self.nodes[b].parent.unwrap_or(p);
        }

        a
    }
}
