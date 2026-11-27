// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     max value per level
    pub fn largest_values(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        let mut result = Vec::new();
        let Some(root_node) = root else {
            return result;
        };

        let mut queue = VecDeque::new();
        queue.push_back(root_node);

        while !queue.is_empty() {
            let mut level_max = i32::MIN;

            for _ in 0..queue.len() {
                if let Some(node) = queue.pop_front() {
                    let n = node.borrow();
                    level_max = level_max.max(n.val);

                    if let Some(left) = n.left.clone() {
                        queue.push_back(left);
                    }
                    if let Some(right) = n.right.clone() {
                        queue.push_back(right);
                    }
                }
            }
            result.push(level_max);
        }

        result
    }
}
