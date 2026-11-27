use std::collections::HashMap;

impl Solution {
    /// @param nums   input values
    /// @param target target expression sum
    /// @return       number of +/- assignments reaching target
    pub fn find_target_sum_ways(nums: Vec<i32>, target: i32) -> i32 {
        fn ways(
            nums: &[i32],
            target: i32,
            i: usize,
            sum: i32,
            memo: &mut HashMap<(usize, i32), i32>,
        ) -> i32 {
            if i == nums.len() {
                return i32::from(sum == target);
            }
            if let Some(&v) = memo.get(&(i, sum)) {
                return v;
            }

            let count = ways(nums, target, i + 1, sum + nums[i], memo)
                + ways(nums, target, i + 1, sum - nums[i], memo);
            memo.insert((i, sum), count);
            count
        }

        ways(&nums, target, 0, 0, &mut HashMap::new())
    }
}
