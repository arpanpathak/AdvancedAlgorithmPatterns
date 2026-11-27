// Idiomatic Rust (Arena / Simplified)
type NodeIndex = usize;

struct Node {
    val: i32,
    children: Vec<NodeIndex>,
}

struct TreeArena {
    nodes: Vec<Node>,
}

impl TreeArena {
    fn new() -> Self {
        Self { nodes: Vec::new() }
    }

    fn alloc(&mut self, val: i32) -> NodeIndex {
        let idx = self.nodes.len();
        self.nodes.push(Node { val, children: Vec::new() });
        idx
    }

    pub fn serialize(&self, root: Option<NodeIndex>) -> String {
        let Some(root_idx) = root else {
            return String::new();
        };

        let mut parts = Vec::new();
        self.dfs_serialize(root_idx, &mut parts);
        parts.join(",")
    }

    fn dfs_serialize(&self, idx: NodeIndex, parts: &mut Vec<String>) {
        let node = &self.nodes[idx];
        parts.push(format!("{}:{}", node.val, node.children.len()));

        for &child in &node.children {
            self.dfs_serialize(child, parts);
        }
    }

    pub fn deserialize(&mut self, data: &str) -> Option<NodeIndex> {
        if data.is_empty() {
            return None;
        }

        let tokens: Vec<&str> = data.split(',').collect();
        let mut cursor = 0;
        self.parse(&tokens, &mut cursor)
    }

    fn parse(&mut self, tokens: &[&str], cursor: &mut usize) -> Option<NodeIndex> {
        let token = *tokens.get(*cursor)?;
        *cursor += 1;

        let (val_str, count_str) = token.split_once(':')?;
        let val = val_str.parse::<i32>().ok()?;
        let count = count_str.parse::<usize>().ok()?;

        let node_idx = self.alloc(val);
        let mut children = Vec::with_capacity(count);

        for _ in 0..count {
            if let Some(child_idx) = self.parse(tokens, cursor) {
                children.push(child_idx);
            }
        }
        self.nodes[node_idx].children = children;
        Some(node_idx)
    }
}
