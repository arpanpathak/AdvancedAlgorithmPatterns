// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     sum of all root-to-leaf numbers
    pub fn sum_numbers(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, so_far: i32) -> i32 {
            let Some(n) = node.as_ref() else {
                return 0;
            };
            let borrowed = n.borrow();
            let next = so_far * 10 + borrowed.val;

            if borrowed.left.is_none() && borrowed.right.is_none() {
                return next;
            }
            dfs(&borrowed.left, next) + dfs(&borrowed.right, next)
        }

        dfs(&root, 0)
    }
}
