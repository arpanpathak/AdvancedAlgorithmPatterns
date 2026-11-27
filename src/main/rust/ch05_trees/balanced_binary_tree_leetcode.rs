// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     true iff height-balanced
    pub fn is_balanced(root: Option<Rc<RefCell<TreeNode>>>) -> bool {
        fn height(node: Option<Rc<RefCell<TreeNode>>>) -> i32 {
            let Some(n) = node else { return 0 };

            let left = height(n.borrow().left.clone());
            if left == -1 {
                return -1;
            }

            let right = height(n.borrow().right.clone());
            if right == -1 {
                return -1;
            }

            if (left - right).abs() > 1 {
                -1
            } else {
                left.max(right) + 1
            }
        }

        height(root) != -1
    }
}
