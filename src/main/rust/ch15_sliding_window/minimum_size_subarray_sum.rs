impl Solution {
    /// @param target minimum sum required
    /// @param nums   positive integers
    /// @return       minimum window length with sum >= target, or 0
    pub fn min_sub_array_len(target: i32, nums: Vec<i32>) -> i32 {
        let mut start = 0usize;
        let mut total = 0i32;
        let mut min_len = usize::MAX;

        for (i, &num) in nums.iter().enumerate() {
            total += num;

            while total >= target {
                min_len = min_len.min(i - start + 1);
                total -= nums[start];
                start += 1;
            }
        }
        if min_len == usize::MAX { 0 } else { min_len as i32 }
    }
}
