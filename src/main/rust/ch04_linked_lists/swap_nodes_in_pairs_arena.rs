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
    fn alloc(&mut self, val: i32, next: Option<NodeIndex>) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next });
        idx
    }

    fn swap_pairs(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let dummy = self.alloc(0, head);
        let mut prev = dummy;

        while let Some(n1) = self.nodes[prev].next {
            let Some(n2) = self.nodes[n1].next else {
                break;
            };
            self.nodes[prev].next = Some(n2);
            self.nodes[n1].next = self.nodes[n2].next;
            self.nodes[n2].next = Some(n1);
            prev = n1;
        }
        self.nodes[dummy].next
    }
}
