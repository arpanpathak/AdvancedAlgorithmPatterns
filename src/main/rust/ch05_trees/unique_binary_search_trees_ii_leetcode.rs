// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param n node count
    /// @return  all BSTs with nodes 1..n
    pub fn generate_trees(n: i32) -> Vec<Option<Rc<RefCell<TreeNode>>>> {
        fn construct(start: i32, end: i32) -> Vec<Option<Rc<RefCell<TreeNode>>>> {
            if start > end {
                return vec![None];
            }

            let mut result = Vec::new();

            for root in start..=end {
                let left_trees = construct(start, root - 1);
                let right_trees = construct(root + 1, end);

                for left in &left_trees {
                    for right in &right_trees {
                        let node = Rc::new(RefCell::new(TreeNode {
                            val: root,
                            left: left.clone(),
                            right: right.clone(),
                        }));
                        result.push(Some(node));
                    }
                }
            }

            result
        }

        if n == 0 { Vec::new() } else { construct(1, n) }
    }
}
