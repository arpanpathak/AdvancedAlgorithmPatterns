// LeetCode Rust Signature
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

impl Solution {
    /// @param root       tree root
    /// @param target_sum target path sum
    /// @return           number of downward paths summing to target_sum
    pub fn path_sum(root: Option<Rc<RefCell<TreeNode>>>, target_sum: i32) -> i32 {
        fn dfs(
            node: Option<Rc<RefCell<TreeNode>>>,
            cur: i64,
            target: i64,
            prefix: &mut HashMap<i64, i32>,
        ) -> i32 {
            let Some(n) = node else { return 0; };
            let n = n.borrow();

            let cur = cur + n.val as i64;
            let mut count = *prefix.get(&(cur - target)).unwrap_or(&0);

            *prefix.entry(cur).or_insert(0) += 1;
            count += dfs(n.left.clone(), cur, target, prefix);
            count += dfs(n.right.clone(), cur, target, prefix);
            if let Some(entry) = prefix.get_mut(&cur) {
                *entry -= 1;
            }

            count
        }

        let mut prefix = HashMap::from([(0_i64, 1_i32)]);
        dfs(root, 0, target_sum as i64, &mut prefix)
    }
}
