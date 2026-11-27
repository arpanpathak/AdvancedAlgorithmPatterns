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
    fn merge_two(
        &mut self,
        mut a: Option<NodeIndex>,
        mut b: Option<NodeIndex>,
    ) -> Option<NodeIndex> {
        let mut head: Option<NodeIndex> = None;
        let mut tail: Option<NodeIndex> = None;

        while let (Some(ia), Some(ib)) = (a, b) {
            let chosen = if self.nodes[ia].val < self.nodes[ib].val {
                a = self.nodes[ia].next;
                ia
            } else {
                b = self.nodes[ib].next;
                ib
            };
            self.nodes[chosen].next = None;
            match tail {
                Some(t) => self.nodes[t].next = Some(chosen),
                None => head = Some(chosen),
            }
            tail = Some(chosen);
        }

        let remaining = a.or(b);
        match tail {
            Some(t) => self.nodes[t].next = remaining,
            None => head = remaining,
        }

        head
    }

    /// Merges k sorted lists in place using bottom-up interval doubling.
    pub fn merge_k_lists(&mut self, heads: &mut [Option<NodeIndex>]) -> Option<NodeIndex> {
        if heads.is_empty() {
            return None;
        }
        let n = heads.len();
        let mut interval = 1;

        while interval < n {
            let mut i = 0;

            while i + interval < n {
                heads[i] = self.merge_two(heads[i], heads[i + interval]);
                i += interval * 2;
            }
            interval *= 2;
        }
        heads[0]
    }
}
