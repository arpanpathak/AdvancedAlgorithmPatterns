// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     max loot
    pub fn rob(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>) -> (i32, i32) {
            let Some(n) = node else {
                return (0, 0);
            };
            let n = n.borrow();

            let left = dfs(n.left.clone());
            let right = dfs(n.right.clone());

            let rob_here = n.val + left.1 + right.1;
            let skip_here = left.0.max(left.1) + right.0.max(right.1);
            (rob_here, skip_here)
        }

        let (rob_root, skip_root) = dfs(root);
        rob_root.max(skip_root)
    }
}
