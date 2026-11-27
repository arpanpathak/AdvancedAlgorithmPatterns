// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root BST root
    /// @param key  value to delete
    /// @return     new root
    pub fn delete_node(
        root: Option<Rc<RefCell<TreeNode>>>,
        key: i32,
    ) -> Option<Rc<RefCell<TreeNode>>> {
        fn min_value(mut node: Rc<RefCell<TreeNode>>) -> i32 {
            loop {
                let next = node.borrow().left.clone();
                match next {
                    Some(left) => node = left,
                    None => return node.borrow().val,
                }
            }
        }

        let node = root?;
        let (val, left, right) = {
            let borrowed = node.borrow();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
        };

        if key < val {
            node.borrow_mut().left = Self::delete_node(left, key);
            return Some(node);
        }
        if key > val {
            node.borrow_mut().right = Self::delete_node(right, key);
            return Some(node);
        }

        if left.is_none() {
            return right;
        }
        let Some(right_node) = right else {
            return left;
        };

        let successor = min_value(right_node.clone());
        node.borrow_mut().val = successor;
        node.borrow_mut().right = Self::delete_node(Some(right_node), successor);
        Some(node)
    }
}
