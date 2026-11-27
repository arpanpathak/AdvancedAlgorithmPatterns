impl Solution {
    /// @param nums input array
    /// @param k    window size
    /// @return     maximum average of any length-k subarray
    pub fn find_max_average(nums: Vec<i32>, k: i32) -> f64 {
        let k = k as usize;
        let mut window_sum = 0f64;
        let mut max_average = f64::NEG_INFINITY;

        for i in 0..nums.len() {
            window_sum += nums[i] as f64;

            if i >= k - 1 {
                max_average = max_average.max(window_sum / k as f64);
                window_sum -= nums[i - k + 1] as f64;
            }
        }

        max_average
    }
}
