// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    next: Option<NodeIndex>,
}

struct CircularListArena {
    nodes: Vec<Node>,
}

impl CircularListArena {
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, next: None });
        idx
    }

    fn insert_after(&mut self, prev: NodeIndex, new_idx: NodeIndex) {
        self.nodes[new_idx].next = self.nodes[prev].next;
        self.nodes[prev].next = Some(new_idx);
    }

    fn insert(&mut self, head: Option<NodeIndex>, insert_val: i32) -> NodeIndex {
        let new_idx = self.alloc(insert_val);
        let Some(head_idx) = head else {
            self.nodes[new_idx].next = Some(new_idx);
            return new_idx;
        };

        let mut cur = head_idx;
        loop {
            let Some(next) = self.nodes[cur].next else { break };
            let cur_val = self.nodes[cur].val;
            let next_val = self.nodes[next].val;

            let in_interval = cur_val <= insert_val && insert_val <= next_val;
            let at_wrap = cur_val > next_val && (insert_val >= cur_val || insert_val <= next_val);

            if in_interval || at_wrap {
                self.insert_after(cur, new_idx);
                return head_idx;
            }

            cur = next;
            if cur == head_idx {
                break;
            }
        }

        self.insert_after(head_idx, new_idx);
        head_idx
    }
}
