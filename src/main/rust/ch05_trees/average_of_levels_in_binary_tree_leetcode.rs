// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    pub fn average_of_levels(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<f64> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let mut result = Vec::new();
        let mut queue = VecDeque::from([root_rc]);

        while !queue.is_empty() {
            let size = queue.len();
            let mut sum = 0.0_f64;

            for _ in 0..size {
                let Some(node_rc) = queue.pop_front() else {
                    break;
                };
                let (val, left, right) = {
                    let borrowed = node_rc.borrow();
                    (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
                };
                sum += val as f64;

                if let Some(lc) = left {
                    queue.push_back(lc);
                }
                if let Some(rc) = right {
                    queue.push_back(rc);
                }
            }

            result.push(sum / size as f64);
        }

        result
    }
}
