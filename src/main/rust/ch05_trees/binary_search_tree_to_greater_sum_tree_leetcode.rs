// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @return     greater-sum tree root
    pub fn bst_to_gst(root: Option<Rc<RefCell<TreeNode>>>) -> Option<Rc<RefCell<TreeNode>>> {
        fn dfs(node: Option<Rc<RefCell<TreeNode>>>, sum: &mut i32) {
            let Some(n) = node else { return };

            dfs(n.borrow().right.clone(), sum);
            *sum += n.borrow().val;
            n.borrow_mut().val = *sum;
            dfs(n.borrow().left.clone(), sum);
        }

        dfs(root.clone(), &mut 0);
        root
    }
}
