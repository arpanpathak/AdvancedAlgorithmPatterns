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
    pub fn boundary_of_binary_tree(&self, root: Option<NodeIndex>) -> Vec<i32> {
        let Some(root_idx) = root else {
            return Vec::new();
        };

        let mut result = vec![self.nodes[root_idx].val];
        self.add_left_boundary(self.nodes[root_idx].left, &mut result);
        self.add_leaves(Some(root_idx), &mut result, true);

        let mut right_boundary = Vec::new();
        self.add_right_boundary(self.nodes[root_idx].right, &mut right_boundary);
        right_boundary.reverse();
        result.extend(right_boundary);

        result
    }

    fn is_leaf(&self, idx: NodeIndex) -> bool {
        let node = &self.nodes[idx];
        node.left.is_none() && node.right.is_none()
    }

    fn add_left_boundary(&self, mut current: Option<NodeIndex>, result: &mut Vec<i32>) {
        while let Some(idx) = current {
            if !self.is_leaf(idx) {
                result.push(self.nodes[idx].val);
            }
            current = self.nodes[idx].left.or(self.nodes[idx].right);
        }
    }

    fn add_leaves(&self, node: Option<NodeIndex>, result: &mut Vec<i32>, is_root: bool) {
        let Some(idx) = node else {
            return;
        };

        if self.is_leaf(idx) && !is_root {
            result.push(self.nodes[idx].val);
            return;
        }

        self.add_leaves(self.nodes[idx].left, result, false);
        self.add_leaves(self.nodes[idx].right, result, false);
    }

    fn add_right_boundary(&self, mut current: Option<NodeIndex>, result: &mut Vec<i32>) {
        while let Some(idx) = current {
            if !self.is_leaf(idx) {
                result.push(self.nodes[idx].val);
            }
            current = self.nodes[idx].right.or(self.nodes[idx].left);
        }
    }
}
