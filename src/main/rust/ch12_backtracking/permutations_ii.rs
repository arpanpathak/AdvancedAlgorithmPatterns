use std::collections::HashSet;

impl Solution {
    /// @param nums array with possible duplicates
    /// @return     all unique permutations
    pub fn permute_unique(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();

        fn backtrack(nums: &mut Vec<i32>, index: usize, result: &mut Vec<Vec<i32>>) {
            if index == nums.len() {
                result.push(nums.clone());
                return;
            }

            let mut seen: HashSet<i32> = HashSet::new();   // values already placed at this slot

            for i in index..nums.len() {
                if !seen.insert(nums[i]) { continue; }     // duplicate subtree

                nums.swap(index, i);
                backtrack(nums, index + 1, result);
                nums.swap(index, i);                       // undo
            }
        }

        backtrack(&mut nums, 0, &mut result);
        result
    }
}
