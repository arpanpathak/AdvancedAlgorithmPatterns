// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    left: Option<NodeIndex>,
    right: Option<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    pub fn recover_tree(&mut self, root: Option<NodeIndex>) {
        let mut first: Option<NodeIndex> = None;
        let mut second: Option<NodeIndex> = None;
        let mut prev: Option<NodeIndex> = None;

        self.inorder(root, &mut first, &mut second, &mut prev);

        if let (Some(f), Some(s)) = (first, second) {
            let temp = self.nodes[f].val;
            self.nodes[f].val = self.nodes[s].val;
            self.nodes[s].val = temp;
        }
    }

    fn inorder(
        &self,
        node: Option<NodeIndex>,
        first: &mut Option<NodeIndex>,
        second: &mut Option<NodeIndex>,
        prev: &mut Option<NodeIndex>,
    ) {
        let Some(idx) = node else {
            return;
        };

        self.inorder(self.nodes[idx].left, first, second, prev);

        if let Some(p) = *prev {
            if self.nodes[p].val > self.nodes[idx].val {
                if first.is_none() {
                    *first = Some(p);
                }
                *second = Some(idx);
            }
        }
        *prev = Some(idx);

        self.inorder(self.nodes[idx].right, first, second, prev);
    }
}
