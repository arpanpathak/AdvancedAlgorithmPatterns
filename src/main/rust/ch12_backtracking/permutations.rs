impl Solution {
    /// @param nums array of distinct integers
    /// @return     every permutation of nums
    pub fn permute(nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut nums = nums;
        let mut result = Vec::new();

        fn backtrack(start: usize, nums: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            if start == nums.len() - 1 {               // one element left: a complete permutation
                result.push(nums.clone());
                return;
            }

            for i in start..nums.len() {
                nums.swap(start, i);                   // swap: choose for position start
                backtrack(start + 1, nums, result);    // fix the rest
                nums.swap(start, i);                   // swap back: undo
            }
        }

        backtrack(0, &mut nums, &mut result);
        result
    }
}
