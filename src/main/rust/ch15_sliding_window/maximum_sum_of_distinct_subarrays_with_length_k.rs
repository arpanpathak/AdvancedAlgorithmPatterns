use std::collections::HashSet;

impl Solution {
    pub fn maximum_subarray_sum(nums: Vec<i32>, k: i32) -> i64 {
        let k = k as usize;
        if nums.len() < k {
            return 0;
        }

        let mut window: HashSet<i32> = HashSet::with_capacity(k);
        let mut window_sum: i64 = 0;
        let mut max_sum: i64 = 0;
        let mut window_start: usize = 0;

        for &num in &nums {
            while window.contains(&num) || window.len() == k {
                let left_val = nums[window_start];
                window.remove(&left_val);
                window_sum -= left_val as i64;
                window_start += 1;
            }

            window_sum += num as i64;
            window.insert(num);

            if window.len() == k {
                max_sum = max_sum.max(window_sum);
            }
        }

        max_sum
    }
}
