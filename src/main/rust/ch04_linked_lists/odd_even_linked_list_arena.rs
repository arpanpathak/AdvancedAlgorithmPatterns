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
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn odd_even_list(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let Some(mut odd) = head else { return None };
        let even_head = self.nodes[odd].next;
        let mut even = even_head;

        while let Some(e) = even {
            let Some(next_odd) = self.nodes[e].next else { break };
            self.nodes[odd].next = Some(next_odd);
            odd = next_odd;

            let next_even = self.nodes[odd].next;
            self.nodes[e].next = next_even;
            even = next_even;
        }

        self.nodes[odd].next = even_head;
        head
    }
}
