// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root the root of the binary tree
    /// @param p    first target node
    /// @param q    second target node
    /// @return     the lowest common ancestor of p and q
    pub fn lowest_common_ancestor(
        root: Option<Rc<RefCell<TreeNode>>>,
        p: Option<Rc<RefCell<TreeNode>>>,
        q: Option<Rc<RefCell<TreeNode>>>,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        let node = root?;
        let is_target = |t: &Option<Rc<RefCell<TreeNode>>>| {
            t.as_ref().is_some_and(|target| Rc::ptr_eq(&node, target))
        };
        if is_target(&p) || is_target(&q) {
            return Some(node);
        }

        let (left_child, right_child) = {
            let n = node.borrow();
            (n.left.clone(), n.right.clone())
        };

        let left = Self::lowest_common_ancestor(left_child, p.clone(), q.clone());
        let right = Self::lowest_common_ancestor(right_child, p, q);

        match (left, right) {
            (Some(_), Some(_)) => Some(node),
            (Some(l), None) => Some(l),
            (None, Some(r)) => Some(r),
            (None, None) => None,
        }
    }
}
