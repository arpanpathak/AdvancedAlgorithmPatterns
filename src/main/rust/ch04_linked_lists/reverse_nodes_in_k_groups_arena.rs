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

    fn reverse_k_group(&mut self, head: Option<NodeIndex>, k: usize) -> Option<NodeIndex> {
        if head.is_none() || k <= 1 {
            return head;
        }

        let dummy = self.alloc(0, head);
        let mut start = dummy;

        loop {
            let mut end = Some(start);

            for _ in 0..k {
                end = end.and_then(|i| self.nodes[i].next);
                if end.is_none() {
                    return self.nodes[dummy].next;
                }
            }

            let tail = end.unwrap();
            let next_group = self.nodes[tail].next;
            let first = self.nodes[start].next.unwrap();

            let mut prev = None;
            let mut cur = Some(first);

            while prev != Some(tail) {
                let idx = cur.unwrap();
                let next = self.nodes[idx].next;
                self.nodes[idx].next = prev;
                prev = Some(idx);
                cur = next;
            }

            self.nodes[start].next = Some(tail);
            self.nodes[first].next = next_group;
            start = first;
        }
    }
}
