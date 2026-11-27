// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param head list head
    /// @return     deep copy with all pointers mirrored
    pub fn copy_random_list(head: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut map: HashMap<usize, Rc<RefCell<Node>>> = HashMap::new();

        let mut cur = head.clone();

        while let Some(node) = cur {
            let key = Rc::as_ptr(&node) as usize;
            let val = node.borrow().val;
            map.insert(key, Rc::new(RefCell::new(Node::new(val))));
            cur = node.borrow().next.clone();
        }

        cur = head.clone();

        while let Some(node) = cur {
            let key = Rc::as_ptr(&node) as usize;
            let clone = Rc::clone(&map[&key]);
            let next = node.borrow().next.as_ref().map(|n| Rc::clone(&map[&(Rc::as_ptr(n) as usize)]));
            let random = node.borrow().random.as_ref().map(|r| Rc::clone(&map[&(Rc::as_ptr(r) as usize)]));

            clone.borrow_mut().next = next;
            clone.borrow_mut().random = random;
            cur = node.borrow().next.clone();
        }

        head.map(|h| Rc::clone(&map[&(Rc::as_ptr(&h) as usize)]))
    }
}
