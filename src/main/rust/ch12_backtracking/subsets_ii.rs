impl Solution {
    /// @param nums array with possible duplicates
    /// @return     all distinct subsets
    pub fn subsets_with_dup(mut nums: Vec<i32>) -> Vec<Vec<i32>> {
        nums.sort_unstable();
        let mut result = Vec::new();

        fn backtrack(nums: &Vec<i32>, start: usize, cur: &mut Vec<i32>, result: &mut Vec<Vec<i32>>) {
            result.push(cur.clone());

            for i in start..nums.len() {
                if i > start && nums[i] == nums[i - 1] { continue; }

                cur.push(nums[i]);
                backtrack(nums, i + 1, cur, result);
                cur.pop();
            }
        }

        backtrack(&nums, 0, &mut Vec::new(), &mut result);
        result
    }
}
