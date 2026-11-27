// LeetCode Rust Signature
use std::rc::Rc;
use std::cell::RefCell;

impl Solution {
    /// @param root BST root
    /// @return     head of the sorted circular doubly-linked list
    pub fn tree_to_doubly_list(root: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        if root.is_none() { return None; }

        let mut first: Option<Rc<RefCell<Node>>> = None;
        let mut last: Option<Rc<RefCell<Node>>> = None;

        fn dfs(node: Option<Rc<RefCell<Node>>>, first: &mut Option<Rc<RefCell<Node>>>,
               last: &mut Option<Rc<RefCell<Node>>>) {
            if let Some(n) = node {
                dfs(n.borrow().left.clone(), first, last);

                if let Some(l) = last.clone() {
                    l.borrow_mut().right = Some(n.clone());
                    n.borrow_mut().left = Some(l);
                } else {
                    *first = Some(n.clone());
                }
                *last = Some(n.clone());

                dfs(n.borrow().right.clone(), first, last);
            }
        }

        dfs(root.clone(), &mut first, &mut last);

        if let (Some(f), Some(l)) = (first.clone(), last.clone()) {
            f.borrow_mut().left = Some(l.clone());
            l.borrow_mut().right = Some(f);
        }

        first
    }
}
