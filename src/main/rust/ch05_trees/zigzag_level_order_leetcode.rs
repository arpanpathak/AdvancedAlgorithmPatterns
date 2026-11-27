// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     zigzag level-order values
    pub fn zigzag_level_order(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let Some(root_node) = root else {
            return result;
        };

        let mut queue = VecDeque::from([root_node]);
        let mut left_to_right = true;

        while !queue.is_empty() {
            let level_size = queue.len();
            let mut level = VecDeque::with_capacity(level_size);

            for _ in 0..level_size {
                if let Some(node) = queue.pop_front() {
                    let n = node.borrow();

                    if left_to_right {
                        level.push_back(n.val);
                    } else {
                        level.push_front(n.val);
                    }

                    if let Some(left) = n.left.as_ref() {
                        queue.push_back(Rc::clone(left));
                    }
                    if let Some(right) = n.right.as_ref() {
                        queue.push_back(Rc::clone(right));
                    }
                }
            }

            result.push(level.into_iter().collect());
            left_to_right = !left_to_right;
        }

        result
    }
}
