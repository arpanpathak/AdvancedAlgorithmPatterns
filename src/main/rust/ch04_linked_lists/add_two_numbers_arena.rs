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

    fn add_two_numbers(
        &mut self,
        mut n1: Option<NodeIndex>,
        mut n2: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0);
        let mut tail = dummy;
        let mut carry = 0;

        while n1.is_some() || n2.is_some() || carry > 0 {
            let v1 = n1.map_or(0, |i| self.nodes[i].val);
            let v2 = n2.map_or(0, |i| self.nodes[i].val);
            let sum = v1 + v2 + carry;

            let next_idx = self.alloc(sum % 10);
            self.nodes[tail].next = Some(next_idx);
            tail = next_idx;
            carry = sum / 10;

            n1 = n1.and_then(|i| self.nodes[i].next);
            n2 = n2.and_then(|i| self.nodes[i].next);
        }

        self.nodes[dummy].next
    }
}
