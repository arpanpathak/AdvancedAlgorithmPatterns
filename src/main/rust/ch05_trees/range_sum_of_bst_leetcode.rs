// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param low  range lower bound
    /// @param high range upper bound
    /// @return     sum of values in [low, high]
    pub fn range_sum_bst(root: Option<Rc<RefCell<TreeNode>>>, low: i32, high: i32) -> i32 {
        let Some(node) = root else {
            return 0;
        };
        let borrowed = node.borrow();
        let val = borrowed.val;
        let left = borrowed.left.clone();
        let right = borrowed.right.clone();
        drop(borrowed);

        let mut sum = if val >= low && val <= high { val } else { 0 };
        if val > low {
            sum += Self::range_sum_bst(left, low, high);
        }
        if val < high {
            sum += Self::range_sum_bst(right, low, high);
        }

        sum
    }
}
