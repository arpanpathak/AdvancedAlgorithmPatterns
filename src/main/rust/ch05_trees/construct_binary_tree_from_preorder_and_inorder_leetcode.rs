// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param preorder preorder traversal (roots first)
    /// @param inorder  inorder traversal (left, root, right)
    /// @return         the rebuilt tree
    pub fn build_tree(preorder: Vec<i32>, inorder: Vec<i32>) -> Option<Rc<RefCell<TreeNode>>> {
        fn build(
            pre: &[i32],
            index: &HashMap<i32, isize>,
            root_idx: &mut usize,
            left: isize,
            right: isize,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            if left > right {
                return None;
            }

            let root_val = pre[*root_idx];
            *root_idx += 1;
            let mid = index[&root_val];

            let left_child = build(pre, index, root_idx, left, mid - 1);
            let right_child = build(pre, index, root_idx, mid + 1, right);

            Some(Rc::new(RefCell::new(TreeNode {
                val: root_val,
                left: left_child,
                right: right_child,
            })))
        }

        let index: HashMap<i32, isize> = inorder
            .iter()
            .enumerate()
            .map(|(i, &v)| (v, i as isize))
            .collect();
        let mut root_idx = 0;

        build(&preorder, &index, &mut root_idx, 0, preorder.len() as isize - 1)
    }
}
