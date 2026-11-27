// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param p first node
    /// @param q second node
    /// @return  their lowest common ancestor
    pub fn lowest_common_ancestor(
        p: Option<Rc<RefCell<Node>>>,
        q: Option<Rc<RefCell<Node>>>,
    ) -> Option<Rc<RefCell<Node>>> {
        let (mut a, mut b) = (p.clone(), q.clone());

        while a.as_ref().map(Rc::as_ptr) != b.as_ref().map(Rc::as_ptr) {
            a = a.and_then(|n| n.borrow().parent.clone()).or_else(|| q.clone());
            b = b.and_then(|n| n.borrow().parent.clone()).or_else(|| p.clone());
        }

        a
    }
}
