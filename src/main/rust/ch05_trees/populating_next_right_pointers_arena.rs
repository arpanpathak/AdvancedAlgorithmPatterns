// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
    next: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn connect(&mut self, root: Option<NodeIndex>) -> Option<NodeIndex> {
        let mut current = root;

        while let Some(level_head) = current {
            let mut next_level_start: Option<NodeIndex> = None;
            let mut prev: Option<NodeIndex> = None;
            let mut cursor = Some(level_head);

            while let Some(idx) = cursor {
                let left = self.nodes[idx].left;
                let right = self.nodes[idx].right;
                let next_in_level = self.nodes[idx].next;

                for child in [left, right].into_iter().flatten() {
                    if let Some(p) = prev {
                        self.nodes[p].next = Some(child);
                    }
                    prev = Some(child);
                    if next_level_start.is_none() {
                        next_level_start = Some(child);
                    }
                }
                cursor = next_in_level;
            }
            current = next_level_start;
        }

        root
    }
}
