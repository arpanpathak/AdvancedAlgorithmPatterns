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

    fn reverse(&mut self, mut head: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut prev = None;

        while let Some(curr) = head {
            let next = self.nodes[curr].next;
            self.nodes[curr].next = prev;
            prev = Some(curr);
            head = next;
        }

        prev
    }

    fn is_palindrome(&mut self, head: Option<NodeIndex>) -> bool {
        let Some(h) = head else { return true };
        if self.nodes[h].next.is_none() {
            return true;
        }

        // Step 1: locate the first middle node
        let mut slow = head;
        let mut fast = head;

        while let Some(f) = fast {
            let Some(f1) = self.nodes[f].next else { break };
            let Some(f2) = self.nodes[f1].next else { break };
            slow = slow.and_then(|s| self.nodes[s].next);
            fast = Some(f2);
        }

        // Step 2: reverse the second half starting at slow.next
        let second_start = slow.and_then(|s| self.nodes[s].next);
        let mut second = self.reverse(second_start);
        let mut first = head;

        // Step 3: compare both halves
        while let (Some(a), Some(b)) = (first, second) {
            if self.nodes[a].val != self.nodes[b].val {
                return false;
            }
            first = self.nodes[a].next;
            second = self.nodes[b].next;
        }

        true
    }
}
