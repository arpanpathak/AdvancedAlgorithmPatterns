// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

struct BSTIterator {
    stack: Vec<Rc<RefCell<TreeNode>>>,
}

impl BSTIterator {
    fn new(root: Option<Rc<RefCell<TreeNode>>>) -> Self {
        let mut it = Self { stack: Vec::new() };
        it.push_left(root);
        it
    }

    fn push_left(&mut self, mut node: Option<Rc<RefCell<TreeNode>>>) {
        while let Some(n) = node {
            self.stack.push(n.clone());
            node = n.borrow().left.clone();
        }
    }

    /// @return the next smallest value
    fn next(&mut self) -> i32 {
        let node = self.stack.pop().unwrap();
        let (val, right) = {
            let n = node.borrow();
            (n.val, n.right.clone())
        };
        self.push_left(right);   // the right subtree's left spine
        val
    }

    /// @return true iff a next value exists
    fn has_next(&self) -> bool {
        !self.stack.is_empty()
    }
}
