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
    fn has_cycle(&self, head: Option<NodeIndex>) -> bool {
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f_next) = self.nodes[f].next else {
                return false;
            };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = self.nodes[f_next].next;

            if slow == fast {
                return true;
            }
        }

        false
    }
}
