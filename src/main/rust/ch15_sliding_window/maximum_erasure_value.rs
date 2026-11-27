use std::collections::HashSet;

impl Solution {
    /// @param nums input array
    /// @return     max sum of a subarray with all distinct elements
    pub fn maximum_unique_subarray(nums: Vec<i32>) -> i32 {
        let mut seen = HashSet::new();
        let (mut total, mut start, mut best) = (0, 0, 0);

        for &num in &nums {
            while seen.contains(&num) {
                total -= nums[start];
                seen.remove(&nums[start]);
                start += 1;
            }
            total += num;
            best = best.max(total);
            seen.insert(num);
        }

        best
    }
}
