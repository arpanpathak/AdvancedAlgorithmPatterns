// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::{HashMap, VecDeque};
use std::rc::Rc;

impl Solution {
    pub fn vertical_traversal(root: Option<Rc<RefCell<TreeNode>>>) -> Vec<Vec<i32>> {
        let Some(root_rc) = root else {
            return Vec::new();
        };

        let mut columns: HashMap<i32, Vec<(i32, i32)>> = HashMap::new();
        let mut queue = VecDeque::from([(root_rc, 0_i32, 0_i32)]);
        let mut min_col = 0;
        let mut max_col = 0;

        while let Some((node_rc, row, col)) = queue.pop_front() {
            let (val, left_child, right_child) = {
                let borrowed = node_rc.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            columns.entry(col).or_default().push((row, val));
            min_col = min_col.min(col);
            max_col = max_col.max(col);

            if let Some(left) = left_child {
                queue.push_back((left, row + 1, col - 1));
            }
            if let Some(right) = right_child {
                queue.push_back((right, row + 1, col + 1));
            }
        }

        let mut result = Vec::with_capacity((max_col - min_col + 1) as usize);

        for col in min_col..=max_col {
            if let Some(mut items) = columns.remove(&col) {
                items.sort_unstable();
                result.push(items.into_iter().map(|(_, val)| val).collect());
            }
        }

        result
    }
}
