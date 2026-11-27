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
    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node {
            val,
            left: None,
            right: None,
        });
        idx
    }

    pub fn recover_from_preorder(traversal: &str) -> (Self, Option<NodeIndex>) {
        let mut arena = Self { nodes: Vec::new() };
        let bytes = traversal.as_bytes();
        let mut index = 0;
        let root = arena.build(bytes, &mut index, 0);
        (arena, root)
    }

    fn build(&mut self, bytes: &[u8], index: &mut usize, depth: usize) -> Option<NodeIndex> {
        if *index >= bytes.len() {
            return None;
        }

        let mut dashes = 0;

        while *index < bytes.len() && bytes[*index] == b'-' {
            dashes += 1;
            *index += 1;
        }

        if dashes != depth {
            *index -= dashes;
            return None;
        }

        let mut value = 0;

        while *index < bytes.len() && bytes[*index].is_ascii_digit() {
            value = value * 10 + (bytes[*index] - b'0') as i32;
            *index += 1;
        }

        let idx = self.alloc(value);
        let left = self.build(bytes, index, depth + 1);
        let right = self.build(bytes, index, depth + 1);
        self.nodes[idx].left = left;
        self.nodes[idx].right = right;
        Some(idx)
    }
}
