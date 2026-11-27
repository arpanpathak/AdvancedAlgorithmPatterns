// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     the rightmost value of each level
    pub fn right_side_view(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, level: usize, right_side: &mut Vec<i32>) {
            let Some(rc) = node else {
                return;
            };

            let n = rc.borrow();
            if level == right_side.len() {
                right_side.push(n.val);
            }

            dfs(&n.right, level + 1, right_side);
            dfs(&n.left, level + 1, right_side);
        }

        let mut right_side = Vec::new();
        dfs(&root, 0, &mut right_side);
        right_side
    }
}
