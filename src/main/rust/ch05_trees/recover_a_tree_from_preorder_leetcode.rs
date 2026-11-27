// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param traversal preorder-with-dashes string
    /// @return          the rebuilt tree root
    pub fn recover_from_preorder(traversal: String) -> Option<Rc<RefCell<TreeNode>>> {
        let bytes = traversal.as_bytes();
        let mut index = 0usize;

        fn build(bytes: &[u8], index: &mut usize, depth: usize) -> Option<Rc<RefCell<TreeNode>>> {
            if *index >= bytes.len() {
                return None;
            }

            let mut dashes = 0;

            while *index < bytes.len() && bytes[*index] == b'-' {
                dashes += 1;
                *index += 1;
            }

            if dashes != depth {
                *index -= dashes;
                return None;
            }

            let mut value = 0;

            while *index < bytes.len() && bytes[*index].is_ascii_digit() {
                value = value * 10 + (bytes[*index] - b'0') as i32;
                *index += 1;
            }

            let node = Rc::new(RefCell::new(TreeNode::new(value)));
            node.borrow_mut().left = build(bytes, index, depth + 1);
            node.borrow_mut().right = build(bytes, index, depth + 1);
            Some(node)
        }

        build(bytes, &mut index, 0)
    }
}
