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
    pub fn get_directions(&self, root: Option<NodeIndex>, start_value: i32, dest_value: i32) -> String {
        let Some(start) = self.find_node(root, start_value) else {
            return String::new();
        };
        let Some(dest) = self.find_node(root, dest_value) else {
            return String::new();
        };
        let ancestor = self.lca(root, start, dest);

        let mut up = Vec::new();
        let mut down = Vec::new();
        self.walk(ancestor, start, &mut up, true);
        self.walk(ancestor, dest, &mut down, false);

        down.reverse();
        up.into_iter().chain(down).collect()
    }

    fn find_node(&self, node: Option<NodeIndex>, key: i32) -> Option<NodeIndex> {
        let idx = node?;
        let n = &self.nodes[idx];
        if n.val == key {
            return Some(idx);
        }
        self.find_node(n.left, key).or_else(|| self.find_node(n.right, key))
    }

    fn lca(&self, node: Option<NodeIndex>, p: NodeIndex, q: NodeIndex) -> Option<NodeIndex> {
        let idx = node?;
        if idx == p || idx == q {
            return Some(idx);
        }

        let left = self.lca(self.nodes[idx].left, p, q);
        let right = self.lca(self.nodes[idx].right, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(idx),
            (Some(_), None) => left,
            _ => right,
        }
    }

    fn walk(&self, node: Option<NodeIndex>, target: NodeIndex, path: &mut Vec<char>, up: bool) -> bool {
        let Some(idx) = node else {
            return false;
        };
        if idx == target {
            return true;
        }

        if self.walk(self.nodes[idx].left, target, path, up) {
            path.push(if up { 'U' } else { 'L' });
            return true;
        }
        if self.walk(self.nodes[idx].right, target, path, up) {
            path.push(if up { 'U' } else { 'R' });
            return true;
        }

        false
    }
}
