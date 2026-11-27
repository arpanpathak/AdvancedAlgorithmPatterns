// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @return     the maximum sum over all paths in the tree
    pub fn max_path_sum(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, ans: &mut i32) -> i32 {
            let Some(rc) = node else {
                return 0;
            };

            let n = rc.borrow();
            let left = dfs(&n.left, ans);
            let right = dfs(&n.right, ans);

            let current_max = (left.max(right) + n.val).max(n.val);
            let max_so_far = current_max.max(left + right + n.val);
            *ans = (*ans).max(max_so_far);

            current_max
        }

        let mut ans = i32::MIN;
        dfs(&root, &mut ans);
        ans
    }
}
