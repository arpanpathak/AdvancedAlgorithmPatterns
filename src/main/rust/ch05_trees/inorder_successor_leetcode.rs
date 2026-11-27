// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param p    target node
    /// @return     inorder successor of p
    pub fn inorder_successor(
        root: Option<Rc<RefCell<TreeNode>>>,
        p: Option<Rc<RefCell<TreeNode>>>,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        let target = p?;
        let p_val = target.borrow().val;
        let mut current = root;
        let mut successor = None;

        while let Some(node) = current {
            let (val, left, right) = {
                let borrowed = node.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            if p_val < val {
                successor = Some(node);
                current = left;
            } else {
                current = right;
            }
        }

        successor
    }
}
