use std::collections::HashMap;

impl Solution {
    /// @param nums input array (may be negative)
    /// @param k    divisor
    /// @return     number of contiguous subarrays with sum divisible by k
    pub fn subarrays_div_by_k(nums: Vec<i32>, k: i32) -> i32 {
        let mut freq = HashMap::from([(0, 1)]);   // the empty prefix (remainder 0)
        let (mut count, mut total) = (0, 0);

        for num in nums {
            total += num;
            let rem = total.rem_euclid(k);        // Euclidean remainder in [0, k)
            count += freq.get(&rem).map_or(0, |&c| c);
            *freq.entry(rem).or_insert(0) += 1;
        }

        count
    }
}
