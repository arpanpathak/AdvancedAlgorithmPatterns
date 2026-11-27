use std::collections::BTreeSet;

impl Solution {
    /// @param nums input array
    /// @return     length of the longest strictly increasing subsequence
    pub fn length_of_lis_bst(nums: Vec<i32>) -> i32 {
        let mut tree = BTreeSet::new();

        for num in nums {
            if let Some(&ceil) = tree.range(num..).next() {
                tree.remove(&ceil);
            }
            tree.insert(num);
        }
        tree.len() as i32
    }
}
