// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head the head of the linked list
    /// @return     the node where the cycle begins, or None if there is no cycle
    pub fn detect_cycle(
        head: Option<Rc<RefCell<ListNode>>>,
    ) -> Option<Rc<RefCell<ListNode>>> {
        let same = |a: &Option<Rc<RefCell<ListNode>>>, b: &Option<Rc<RefCell<ListNode>>>| {
            matches!((a, b), (Some(x), Some(y)) if Rc::ptr_eq(x, y))
        };

        let mut slow = head.clone();
        let mut fast = head.clone();

        loop {
            let f = fast?;
            let f_next = f.borrow().next.clone()?;
            slow = slow.and_then(|s| s.borrow().next.clone());
            fast = f_next.borrow().next.clone();

            if same(&slow, &fast) {
                break;
            }
        }

        let mut entry = head;

        while !same(&entry, &slow) {
            entry = entry.and_then(|e| e.borrow().next.clone());
            slow = slow.and_then(|s| s.borrow().next.clone());
        }

        entry
    }
}
