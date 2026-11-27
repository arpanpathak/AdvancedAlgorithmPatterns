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
    pub fn build_tree(inorder: &[i32], postorder: &[i32]) -> (Self, Option<NodeIndex>) {
        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();

        let mut arena = Self {
            nodes: Vec::with_capacity(postorder.len()),
        };
        let mut post_idx = postorder.len() as isize - 1;
        let root = arena.build(
            postorder,
            &index,
            &mut post_idx,
            0,
            inorder.len() as isize - 1,
        );
        (arena, root)
    }

    fn build(
        &mut self,
        postorder: &[i32],
        index: &HashMap<i32, isize>,
        post_idx: &mut isize,
        left: isize,
        right: isize,
    ) -> Option<NodeIndex> {
        if left > right || *post_idx < 0 {
            return None;
        }

        let root_val = postorder[*post_idx as usize];
        *post_idx -= 1;
        let Some(&mid) = index.get(&root_val) else {
            return None;
        };

        let right_child = self.build(postorder, index, post_idx, mid + 1, right);
        let left_child = self.build(postorder, index, post_idx, left, mid - 1);

        let id = self.nodes.len();
        self.nodes.push(Node {
            val: root_val,
            left: left_child,
            right: right_child,
        });
        Some(id)
    }
}
