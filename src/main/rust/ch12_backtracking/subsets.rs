impl Solution {
    /// @param nums array of distinct integers
    /// @return     every subset of nums (the power set)
    pub fn subsets(nums: Vec<i32>) -> Vec<Vec<i32>> {
        let mut result = Vec::new();
        let mut current = Vec::new();

        fn backtrack(start: usize, nums: &Vec<i32>, current: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            result.push(current.clone());      // record this node: it IS a subset

            for i in start..nums.len() {
                current.push(nums[i]);         // include nums[i]
                backtrack(i + 1, nums, current, result);
                current.pop();                 // undo
            }
        }

        backtrack(0, &nums, &mut current, &mut result);
        result
    }
}
