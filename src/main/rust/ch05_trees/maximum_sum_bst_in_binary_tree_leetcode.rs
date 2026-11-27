// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

struct SubtreeInfo {
    is_bst: bool,
    sum: i32,
    min_val: i32,
    max_val: i32,
}

impl Solution {
    pub fn max_sum_bst(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn dfs(node: &Option<Rc<RefCell<TreeNode>>>, max_sum: &mut i32) -> SubtreeInfo {
            let Some(node_rc) = node else {
                return SubtreeInfo {
                    is_bst: true,
                    sum: 0,
                    min_val: i32::MAX,
                    max_val: i32::MIN,
                };
            };

            let (val, left_child, right_child) = {
                let borrowed = node_rc.borrow();
                (borrowed.val, borrowed.left.clone(), borrowed.right.clone())
            };

            let left = dfs(&left_child, max_sum);
            let right = dfs(&right_child, max_sum);

            if left.is_bst && right.is_bst && val > left.max_val && val < right.min_val {
                let sum = val + left.sum + right.sum;
                *max_sum = (*max_sum).max(sum);
                return SubtreeInfo {
                    is_bst: true,
                    sum,
                    min_val: val.min(left.min_val),
                    max_val: val.max(right.max_val),
                };
            }

            SubtreeInfo {
                is_bst: false,
                sum: 0,
                min_val: 0,
                max_val: 0,
            }
        }

        let mut max_sum = 0;
        dfs(&root, &mut max_sum);
        max_sum
    }
}
