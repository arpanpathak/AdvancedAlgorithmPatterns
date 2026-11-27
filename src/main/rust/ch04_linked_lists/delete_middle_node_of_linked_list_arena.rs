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
    fn delete_middle(&mut self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let head_idx = head?;
        if self.nodes[head_idx].next.is_none() {
            return None;
        }

        let mut prev: Option<NodeIndex> = None;
        let mut slow = Some(head_idx);
        let mut fast = Some(head_idx);

        while let Some(f) = fast {
            let Some(f_next) = self.nodes[f].next else { break };
            prev = slow;
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;
        }

        if let (Some(p), Some(s)) = (prev, slow) {
            self.nodes[p].next = self.nodes[s].next;
        }
        Some(head_idx)
    }
}
