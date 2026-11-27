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

    pub fn serialize(&self, root: Option<NodeIndex>) -> String {
        let mut parts = Vec::new();
        self.write_preorder(root, &mut parts);
        parts.join(",")
    }

    fn write_preorder(&self, node: Option<NodeIndex>, parts: &mut Vec<String>) {
        let Some(idx) = node else {
            parts.push("null".to_string());
            return;
        };
        let n = &self.nodes[idx];
        parts.push(n.val.to_string());
        self.write_preorder(n.left, parts);
        self.write_preorder(n.right, parts);
    }

    pub fn deserialize(data: &str) -> (Self, Option<NodeIndex>) {
        let mut arena = Self { nodes: Vec::new() };
        let mut tokens = data.split(',');
        let root = arena.read_preorder(&mut tokens);
        (arena, root)
    }

    fn read_preorder<'a>(&mut self, tokens: &mut std::str::Split<'a, char>) -> Option<NodeIndex> {
        let token = tokens.next()?;
        if token == "null" || token.is_empty() {
            return None;
        }
        let val = token.parse().ok()?;
        let idx = self.alloc(val);
        let left = self.read_preorder(tokens);
        let right = self.read_preorder(tokens);
        self.nodes[idx].left = left;
        self.nodes[idx].right = right;
        Some(idx)
    }
}
