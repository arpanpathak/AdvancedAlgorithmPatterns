// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head_a first list
    /// @param head_b second list
    /// @return       intersection node or None
    pub fn get_intersection_node(
        head_a: Option<Rc<RefCell<ListNode>>>,
        head_b: Option<Rc<RefCell<ListNode>>>,
    ) -> Option<Rc<RefCell<ListNode>>> {
        let same_node = |x: &Option<Rc<RefCell<ListNode>>>, y: &Option<Rc<RefCell<ListNode>>>| {
            match (x, y) {
                (Some(a), Some(b)) => Rc::ptr_eq(a, b),
                (None, None) => true,
                _ => false,
            }
        };

        let (mut a, mut b) = (head_a.clone(), head_b.clone());

        while !same_node(&a, &b) {
            a = match a {
                Some(node) => node.borrow().next.clone(),
                None => head_b.clone(),
            };
            b = match b {
                Some(node) => node.borrow().next.clone(),
                None => head_a.clone(),
            };
        }

        a
    }
}
