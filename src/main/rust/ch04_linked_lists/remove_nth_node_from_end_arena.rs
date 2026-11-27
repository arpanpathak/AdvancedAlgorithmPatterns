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

    fn remove_nth_from_end(
        &mut self,
        head: Option<NodeIndex>,
        n: usize,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0, head);
        let mut fast = Some(dummy);
        let mut slow = dummy;

        for _ in 0..n {
            fast = fast.and_then(|i| self.nodes[i].next);
        }

        while let Some(f) = fast.and_then(|i| self.nodes[i].next) {
            fast = Some(f);
            slow = self.nodes[slow].next.unwrap();
        }

        if let Some(victim) = self.nodes[slow].next {
            self.nodes[slow].next = self.nodes[victim].next;
        }
        self.nodes[dummy].next
    }
}
