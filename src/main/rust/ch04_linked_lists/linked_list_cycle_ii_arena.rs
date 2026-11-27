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
    fn detect_cycle(&self, head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut slow = head;
        let mut fast = head;

        // Phase 1: find a meeting point inside the cycle
        loop {
            let f = fast?;
            let f_next = self.nodes[f].next?;
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;

            if slow == fast {
                break;
            }
        }

        // Phase 2: advance head and meeting pointers in lockstep to the entry
        let mut entry = head;

        while entry != slow {
            entry = entry.and_then(|e| self.nodes[e].next);
            slow = slow.and_then(|s| self.nodes[s].next);
        }

        entry
    }
}
