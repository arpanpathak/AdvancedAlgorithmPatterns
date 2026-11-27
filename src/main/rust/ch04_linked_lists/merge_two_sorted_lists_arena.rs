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

    fn merge_two_lists(
        &mut self,
        mut a: Option<NodeIndex>,
        mut b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let dummy = self.alloc(0);
        let mut tail = dummy;

        while let (Some(ia), Some(ib)) = (a, b) {
            if self.nodes[ia].val <= self.nodes[ib].val {
                self.nodes[tail].next = Some(ia);
                a = self.nodes[ia].next;
                tail = ia;
            } else {
                self.nodes[tail].next = Some(ib);
                b = self.nodes[ib].next;
                tail = ib;
            }
        }

        self.nodes[tail].next = a.or(b);
        self.nodes[dummy].next
    }
}
