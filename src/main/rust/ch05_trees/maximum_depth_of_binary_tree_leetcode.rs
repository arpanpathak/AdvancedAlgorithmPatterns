// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the maximum depth (longest root-to-leaf node count)
    pub fn max_depth(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        let Some(node) = root else { return 0; };
        let n = node.borrow();
        1 + Self::max_depth(n.left.clone()).max(Self::max_depth(n.right.clone()))
    }
}
