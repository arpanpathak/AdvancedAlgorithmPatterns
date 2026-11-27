// LeetCode Rust Signature
use std::cell::RefCell;
use std::rc::Rc;

impl Solution {
    /// @param root tree root
    /// @return     longest path between any two nodes (in edges)
    pub fn diameter_of_binary_tree(root: Option<Rc<RefCell<TreeNode>>>) -> i32 {
        fn height(node: Option<Rc<RefCell<TreeNode>>>, max_diameter: &mut i32) -> i32 {
            let Some(n) = node else {
                return -1; // edge-based height: null = -1
            };
            let n = n.borrow();

            let left = height(n.left.clone(), max_diameter);
            let right = height(n.right.clone(), max_diameter);

            *max_diameter = (*max_diameter).max(2 + left + right);
            1 + left.max(right)
        }

        let mut max_diameter = 0;
        height(root, &mut max_diameter);
        max_diameter
    }
}
