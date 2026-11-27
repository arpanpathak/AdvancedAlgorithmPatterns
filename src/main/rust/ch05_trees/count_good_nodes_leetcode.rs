// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     number of good nodes
    pub fn good_nodes(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, max_so_far: i32) -> i32 {
            let Some(rc) = node else {
                return 0;
            };

            let n = rc.borrow();
            let new_max = max_so_far.max(n.val);
            let good = i32::from(n.val >= max_so_far);

            good + dfs(&n.left, new_max) + dfs(&n.right, new_max)
        }

        dfs(&root, i32::MIN)
    }
}
