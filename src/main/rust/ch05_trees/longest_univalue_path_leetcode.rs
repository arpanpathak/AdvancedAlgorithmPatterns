// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     length of the longest univalue path (in edges)
    pub fn longest_univalue_path(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>, best: &mut i32) -> i32 {
            let Some(n) = node else { return 0; };
            let n = n.borrow();

            let left = dfs(n.left.clone(), best);
            let right = dfs(n.right.clone(), best);

            let cl = if n.left.as_ref().is_some_and(|l| l.borrow().val == n.val) {
                left + 1
            } else {
                0
            };
            let cr = if n.right.as_ref().is_some_and(|r| r.borrow().val == n.val) {
                right + 1
            } else {
                0
            };

            *best = (*best).max(cl + cr);
            cl.max(cr)
        }

        let mut best = 0;
        dfs(root, &mut best);
        best
    }
}
