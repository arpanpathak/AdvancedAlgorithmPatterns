// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    pub fn build_tree(inorder: Vec<i32>, postorder: Vec<i32>) -> Option<Rc<RefCell<TreeNode>>> {
        fn build(
            postorder: &[i32],
            index: &HashMap<i32, isize>,
            post_idx: &mut isize,
            left: isize,
            right: isize,
        ) -> Option<Rc<RefCell<TreeNode>>> {
            if left > right || *post_idx < 0 {
                return None;
            }

            let root_val = postorder[*post_idx as usize];
            *post_idx -= 1;
            let Some(&mid) = index.get(&root_val) else {
                return None;
            };

            let right_child = build(postorder, index, post_idx, mid + 1, right);
            let left_child = build(postorder, index, post_idx, left, mid - 1);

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
        let mut post_idx = postorder.len() as isize - 1;

        build(
            &postorder,
            &index,
            &mut post_idx,
            0,
            inorder.len() as isize - 1,
        )
    }
}
