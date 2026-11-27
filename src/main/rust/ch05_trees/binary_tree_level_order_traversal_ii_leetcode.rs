// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     bottom-up level order
    pub fn level_order_bottom(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let Some(root_node) = root else { return Vec::new() };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_node]);

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = Vec::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(node) = queue.pop_front() {
                    let borrowed = node.borrow();
                    level.push(borrowed.val);
                    if let Some(left) = borrowed.left.clone() {
                        queue.push_back(left);
                    }
                    if let Some(right) = borrowed.right.clone() {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level);
        }

        result.reverse();
        result
    }
}
