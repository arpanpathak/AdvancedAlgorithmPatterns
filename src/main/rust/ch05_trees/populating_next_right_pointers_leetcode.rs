// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     root with next pointers filled
    pub fn connect(root: Option<Rc<RefCell<Node>>>) -> Option<Rc<RefCell<Node>>> {
        let mut current = root.clone();

        while let Some(level_head) = current {
            let mut next_start: Option<Rc<RefCell<Node>>> = None;
            let mut prev: Option<Rc<RefCell<Node>>> = None;
            let mut cursor = Some(level_head);

            while let Some(node) = cursor {
                let (left, right, next_in_level) = {
                    let borrowed = node.borrow();
                    (
                        borrowed.left.clone(),
                        borrowed.right.clone(),
                        borrowed.next.clone(),
                    )
                };

                for child in [left, right].into_iter().flatten() {
                    if let Some(p) = prev {
                        p.borrow_mut().next = Some(child.clone());
                    }
                    if next_start.is_none() {
                        next_start = Some(child.clone());
                    }
                    prev = Some(child);
                }
                cursor = next_in_level;
            }
            current = next_start;
        }

        root
    }
}
