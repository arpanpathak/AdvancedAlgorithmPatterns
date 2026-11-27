// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    pub fn closest_value(root: Option<Rc<RefCell<TreeNode>>>, target: f64) -> i32 {
        let Some(root_rc) = root else {
            return 0;
        };

        let mut closest = root_rc.borrow().val;
        let mut current = Some(root_rc);

        while let Some(node_rc) = current {
            let (val, next) = {
                let borrowed = node_rc.borrow();
                let next = if target < borrowed.val as f64 {
                    borrowed.left.clone()
                } else {
                    borrowed.right.clone()
                };
                (borrowed.val, next)
            };

            let curr_dist = (val as f64 - target).abs();
            let best_dist = (closest as f64 - target).abs();

            if curr_dist < best_dist || (curr_dist == best_dist && val < closest) {
                closest = val;
            }

            current = next;
        }

        closest
    }
}
