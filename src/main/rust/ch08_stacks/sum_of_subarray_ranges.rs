impl Solution {
    /// @param nums input array
    /// @return     sum of (max - min) over subarrays
    pub fn sub_array_ranges(nums: Vec<i32>) -> i64 {
        fn contribution_sum(nums: &[i32], for_min: bool) -> i64 {
            let n = nums.len();
            let mut stack: Vec<usize> = Vec::with_capacity(n + 1);
            let mut total = 0i64;

            for i in 0..=n {
                let curr = if i < n {
                    nums[i] as i64
                } else if for_min {
                    i64::MIN
                } else {
                    i64::MAX
                };

                while stack.last().is_some_and(|&top| {
                    if for_min { curr < nums[top] as i64 } else { curr > nums[top] as i64 }
                }) {
                    if let Some(mid) = stack.pop() {
                        let left = stack.last().map_or(-1, |&j| j as i64);
                        total += nums[mid] as i64 * (mid as i64 - left) * (i as i64 - mid as i64);
                    }
                }
                stack.push(i);
            }

            total
        }

        contribution_sum(&nums, false) - contribution_sum(&nums, true)
    }
}
