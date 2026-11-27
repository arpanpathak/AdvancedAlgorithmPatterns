// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head the head of the linked list
    /// @return     true iff the list contains a cycle
    pub fn has_cycle(head: Option<Rc<RefCell<ListNode>>>) -> bool {
        let mut slow = head.clone();
        let mut fast = head;

        while let Some(f_node) = fast {
            let Some(f_next) = f_node.borrow().next.clone() else {
                return false;
            };
            slow = slow.and_then(|s| s.borrow().next.clone());
            fast = f_next.borrow().next.clone();

            if let (Some(s), Some(f)) = (&slow, &fast) {
                if Rc::ptr_eq(s, f) {
                    return true;
                }
            }
        }

        false
    }
}
