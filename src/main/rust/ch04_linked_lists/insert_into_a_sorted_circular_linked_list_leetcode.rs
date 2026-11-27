// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param head       any node of the sorted circular list (or null)
    /// @param insert_val value to insert
    /// @return           a node of the updated list
    pub fn insert(
        head: Option<Rc<RefCell<Node>>>,
        insert_val: i32,
    ) -> Option<Rc<RefCell<Node>>> {
        let new_node = Rc::new(RefCell::new(Node::new(insert_val)));
        let Some(head) = head else {
            new_node.borrow_mut().next = Some(Rc::clone(&new_node));
            return Some(new_node);
        };

        let mut cur = Rc::clone(&head);
        loop {
            let next = Rc::clone(cur.borrow().next.as_ref().unwrap());
            let cur_val = cur.borrow().val;
            let next_val = next.borrow().val;

            let in_interval = cur_val <= insert_val && insert_val <= next_val;
            let at_wrap = cur_val > next_val && (insert_val >= cur_val || insert_val <= next_val);

            if in_interval || at_wrap {
                new_node.borrow_mut().next = Some(next);
                cur.borrow_mut().next = Some(new_node);
                return Some(head);
            }

            cur = next;
            if Rc::ptr_eq(&cur, &head) {
                break;
            }
        }

        new_node.borrow_mut().next = head.borrow().next.clone();
        head.borrow_mut().next = Some(new_node);
        Some(head)
    }
}
