// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root1 first tree
    /// @param root2 second tree
    /// @return      true iff leaf sequences match
    pub fn leaf_similar(
        root1: Option<Rc<RefCell<TreeNode>>>,
        root2: Option<Rc<RefCell<TreeNode>>>,
    ) -> bool {
        fn collect(node: Option<Rc<RefCell<TreeNode>>>, out: &mut Vec<i32>) {
            let Some(n) = node else {
                return;
            };
            let borrowed = n.borrow();
            let left = borrowed.left.clone();
            let right = borrowed.right.clone();

            if left.is_none() && right.is_none() {
                out.push(borrowed.val);
                return;
            }
            collect(left, out);
            collect(right, out);
        }

        let (mut a, mut b) = (Vec::new(), Vec::new());
        collect(root1, &mut a);
        collect(root2, &mut b);
        a == b
    }
}
