// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::VecDeque;
use std::rc::Rc;

impl Solution {
    pub fn width_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        let Some(root_rc) = root else {
            return 0;
        };

        let mut queue = VecDeque::from([(root_rc, 0_u64)]);
        let mut max_width = 0_u64;

        while !queue.is_empty() {
            let level_size = queue.len();
            let Some(&(_, left)) = queue.front() else {
                break;
            };
            let mut right = left;

            for _ in 0..level_size {
                let Some((node_rc, pos)) = queue.pop_front() else {
                    break;
                };
                right = pos;
                let norm = pos - left;

                let (left_child, right_child) = {
                    let borrowed = node_rc.borrow();
                    (borrowed.left.clone(), borrowed.right.clone())
                };

                if let Some(lc) = left_child {
                    queue.push_back((lc, 2 * norm + 1));
                }
                if let Some(rc) = right_child {
                    queue.push_back((rc, 2 * norm + 2));
                }
            }

            max_width = max_width.max(right - left + 1);
        }

        max_width as i32
    }
}
