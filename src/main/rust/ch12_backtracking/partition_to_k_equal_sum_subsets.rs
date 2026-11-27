impl Solution {
    /// @param nums input array
    /// @param k    number of equal-sum subsets
    /// @return     true iff nums partitions into k equal-sum subsets
    pub fn can_partition_k_subsets(nums: Vec<i32>, k: i32) -> bool {
        let total: i32 = nums.iter().sum();
        if total % k != 0 { return false; }            // equal sums need an integer target

        let target = total / k;
        let mut nums = nums;
        nums.sort_unstable_by(|a, b| b.cmp(a));        // big-first: fail fast
        let mut used = vec![false; nums.len()];

        fn backtrack(start: usize, cur: i32, remaining: i32, target: i32,
                     nums: &Vec<i32>, used: &mut Vec<bool>) -> bool {
            if remaining == 0 { return true; }
            if cur == target {
                return backtrack(0, 0, remaining - 1, target, nums, used);   // complete
            }

            for i in start..nums.len() {
                if !used[i] && cur + nums[i] <= target {
                    used[i] = true;
                    if backtrack(i + 1, cur + nums[i], remaining, target, nums, used) {
                        return true;
                    }
                    used[i] = false;                   // undo
                }
            }

            false
        }

        backtrack(0, 0, k, target, &nums, &mut used)
    }
}
