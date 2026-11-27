// Idiomatic Rust (Arena / Simplified)
use std::collections::HashMap;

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
    pub fn build_tree(preorder: &[i32], inorder: &[i32]) -> (Self, Option<NodeIndex>) {
        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();

        let mut arena = Self {
            nodes: Vec::with_capacity(preorder.len()),
        };
        let mut root_idx = 0;
        let root = arena.build(
            preorder,
            &index,
            &mut root_idx,
            0,
            preorder.len() as isize - 1,
        );
        (arena, root)
    }

    fn build(
        &mut self,
        pre: &[i32],
        index: &HashMap<i32, isize>,
        root_idx: &mut usize,
        left: isize,
        right: isize,
    ) -> Option<NodeIndex> {
        if left > right {
            return None;
        }

        let root_val = pre[*root_idx];
        *root_idx += 1;
        let mid = index[&root_val];

        let left_child = self.build(pre, index, root_idx, left, mid - 1);
        let right_child = self.build(pre, index, root_idx, mid + 1, right);

        let id = self.nodes.len();
        self.nodes.push(Node {
            val: root_val,
            left: left_child,
            right: right_child,
        });
        Some(id)
    }
}
