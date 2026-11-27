impl Solution {
    /// @param nums input array
    /// @param k    number of subarrays
    /// @return     minimized largest subarray sum
    pub fn split_array(nums: Vec<i32>, k: i32) -> i32 {
        let can_split = |cap: i64| -> bool {
            let mut parts = 1i64;
            let mut running = 0i64;

            for &num in &nums {
                let value = num as i64;
                if running + value > cap {
                    parts += 1;
                    running = 0;
                }
                running += value;
            }
            parts <= k as i64
        };

        let mut lo = nums.iter().max().map_or(0, |&v| v as i64);
        let mut hi: i64 = nums.iter().map(|&v| v as i64).sum();

        while lo < hi {
            let mid = lo + (hi - lo) / 2;
            if can_split(mid) {
                hi = mid;
            } else {
                lo = mid + 1;
            }
        }
        lo as i32
    }
}
