// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    pub fn boundary_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<i32> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let (root_val, left_start, right_start) = {
            let borrowed = root_rc.borrow();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
        };

        let mut result = vec![root_val];
        Self::add_left_boundary(left_start, &mut result);
        Self::add_leaves(&Some(root_rc), &mut result, true);

        let mut right_boundary = Vec::new();
        Self::add_right_boundary(right_start, &mut right_boundary);
        right_boundary.reverse();
        result.extend(right_boundary);

        result
    }

    fn add_left_boundary(mut current: Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>) {
        while let Some(node_rc) = current {
            let (val, next) = {
                let node = node_rc.borrow();
                let is_leaf = node.left.is_none() && node.right.is_none();
                let next = node.left.clone().or_else(|| node.right.clone());
                (if is_leaf { None } else { Some(node.val) }, next)
            };

            if let Some(v) = val {
                result.push(v);
            }
            current = next;
        }
    }

    fn add_leaves(node: &Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>, is_root: bool) {
        let Some(node_rc) = node else {
            return;
        };

        let (val, left, right, is_leaf) = {
            let borrowed = node_rc.borrow();
            let is_leaf = borrowed.left.is_none() && borrowed.right.is_none();
            (borrowed.val, borrowed.left.clone(), borrowed.right.clone(), is_leaf)
        };

        if is_leaf && !is_root {
            result.push(val);
            return;
        }

        Self::add_leaves(&left, result, false);
        Self::add_leaves(&right, result, false);
    }

    fn add_right_boundary(mut current: Option<Rc<RefCell<TreeNode>>>, result: &mut Vec<i32>) {
        while let Some(node_rc) = current {
            let (val, next) = {
                let node = node_rc.borrow();
                let is_leaf = node.left.is_none() && node.right.is_none();
                let next = node.right.clone().or_else(|| node.left.clone());
                (if is_leaf { None } else { Some(node.val) }, next)
            };

            if let Some(v) = val {
                result.push(v);
            }
            current = next;
        }
    }
}
