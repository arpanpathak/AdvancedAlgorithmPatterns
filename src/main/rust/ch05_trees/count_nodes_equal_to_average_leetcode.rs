// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     count of nodes equal to their subtree average
    pub fn average_of_subtree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, count: &mut i32) -> (i32, i32) {
            let Some(rc) = node else {
                return (0, 0);
            };

            let n = rc.borrow();
            let (ls, lc) = dfs(&n.left, count);
            let (rs, rc_count) = dfs(&n.right, count);

            let sum = n.val + ls + rs;
            let size = 1 + lc + rc_count;

            if n.val == sum / size {
                *count += 1;
            }
            (sum, size)
        }

        let mut count = 0;
        dfs(&root, &mut count);
        count
    }
}
