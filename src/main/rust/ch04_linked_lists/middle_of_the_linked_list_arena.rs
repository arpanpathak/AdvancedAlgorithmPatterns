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

    fn middle_node(&self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f1) = self.nodes[f].next else { break };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f1].next;
        }

        slow
    }
}
