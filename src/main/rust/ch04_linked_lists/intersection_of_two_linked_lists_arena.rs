// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct ListArena {
    nodes: Vec<Node>,
}

impl ListArena {
    fn get_intersection_node(
        &self,
        head_a: Option<NodeIndex>,
        head_b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let (mut a, mut b) = (head_a, head_b);

        while a != b {
            a = match a {
                Some(idx) => self.nodes[idx].next,
                None => head_b,
            };
            b = match b {
                Some(idx) => self.nodes[idx].next,
                None => head_a,
            };
        }

        a
    }
}
