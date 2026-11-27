use std::collections::HashMap;

impl Solution {
    /// @param nums input array (may contain negatives)
    /// @param k    target subarray sum
    /// @return     number of contiguous subarrays with sum == k
    pub fn subarray_sum(nums: Vec<i32>, k: i32) -> i32 {
        let mut freq = HashMap::from([(0, 1)]);   // the empty prefix
        let (mut count, mut total) = (0, 0);

        for num in nums {
            total += num;
            count += freq.get(&(total - k)).map_or(0, |&c| c);
            *freq.entry(total).or_insert(0) += 1;
        }

        count
    }
}
