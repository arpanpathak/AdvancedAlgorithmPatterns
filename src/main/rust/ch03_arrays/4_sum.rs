use std::cmp::Ordering;

impl Solution {
    /// @param nums   input array
    /// @param target target sum
    /// @return       all quadruplets
    pub fn four_sum(mut nums: Vec<i32>, target: i32) -> Vec<Vec<i32>> {
        nums.sort_unstable();

        fn two_sum(nums: &[i32], target: i64, start: usize) -> Vec<Vec<i32>> {
            let (mut left, mut right) = (start, nums.len() - 1);
            let mut result = Vec::new();

            while left < right {
                let sum = nums[left] as i64 + nums[right] as i64;
                match sum.cmp(&target) {
                    Ordering::Less => left += 1,
                    Ordering::Greater => right -= 1,
                    Ordering::Equal => {
                        result.push(vec![nums[left], nums[right]]);
                        left += 1;
                        right -= 1;

                        while left < right && nums[left] == nums[left - 1] { left += 1; }
                        while left < right && nums[right] == nums[right + 1] { right -= 1; }
                    }
                }
            }

            result
        }

        fn k_sum(nums: &[i32], target: i64, start: usize, k: i64) -> Vec<Vec<i32>> {
            if start == nums.len()
                || nums[start] as i64 * k > target
                || target > *nums.last().unwrap() as i64 * k
            {
                return Vec::new();
            }
            if k == 2 {
                return two_sum(nums, target, start);
            }

            let mut result = Vec::new();

            for i in start..nums.len() {
                if i > start && nums[i] == nums[i - 1] { continue; }
                for mut sub in k_sum(nums, target - nums[i] as i64, i + 1, k - 1) {
                    sub.insert(0, nums[i]);
                    result.push(sub);
                }
            }

            result
        }

        k_sum(&nums, target as i64, 0, 4)
    }
}
