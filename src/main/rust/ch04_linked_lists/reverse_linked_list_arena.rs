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
    fn reverse_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut prev = None;
        let mut cur = head;

        while let Some(i) = cur {
            let next = self.nodes[i].next;
            self.nodes[i].next = prev;
            prev = Some(i);
            cur = next;
        }

        prev
    }
}
