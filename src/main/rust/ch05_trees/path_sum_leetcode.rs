// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root       tree root
    /// @param target_sum target sum
    /// @return           true iff a root-to-leaf path sums to it
    pub fn has_path_sum(root: Option<Rc<RefCell<TreeNode>>>, target_sum: i32) -> bool {
        let Some(node) = root else {
            return false;
        };
        let borrowed = node.borrow();
        let val = borrowed.val;
        let left = borrowed.left.clone();
        let right = borrowed.right.clone();
        drop(borrowed);

        if left.is_none() && right.is_none() {
            return target_sum == val;
        }

        let remaining = target_sum - val;
        Self::has_path_sum(left, remaining) || Self::has_path_sum(right, remaining)
    }
}
