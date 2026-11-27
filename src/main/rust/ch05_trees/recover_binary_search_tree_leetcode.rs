// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root with exactly two swapped nodes
    pub fn recover_tree(root: &mut Option<Rc<RefCell<TreeNode>>>) {
        let mut first: Option<Rc<RefCell<TreeNode>>> = None;
        let mut second: Option<Rc<RefCell<TreeNode>>> = None;
        let mut prev: Option<Rc<RefCell<TreeNode>>> = None;

        fn dfs(
            node: Option<Rc<RefCell<TreeNode>>>,
            first: &mut Option<Rc<RefCell<TreeNode>>>,
            second: &mut Option<Rc<RefCell<TreeNode>>>,
            prev: &mut Option<Rc<RefCell<TreeNode>>>,
        ) {
            let Some(n) = node else {
                return;
            };
            let (left, right, val) = {
                let borrowed = n.borrow();
                (borrowed.left.clone(), borrowed.right.clone(), borrowed.val)
            };

            dfs(left, first, second, prev);

            if let Some(p) = prev.clone() {
                if p.borrow().val > val {
                    if first.is_none() {
                        *first = Some(p);
                    }
                    *second = Some(n.clone());
                }
            }
            *prev = Some(n);

            dfs(right, first, second, prev);
        }

        dfs(root.clone(), &mut first, &mut second, &mut prev);
        if let (Some(f), Some(s)) = (first, second) {
            std::mem::swap(&mut f.borrow_mut().val, &mut s.borrow_mut().val);
        }
    }
}
