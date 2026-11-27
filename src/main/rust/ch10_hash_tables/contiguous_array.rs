use std::collections::HashMap;

impl Solution {
    /// @param nums binary array
    /// @return     longest balanced subarray length
    pub fn find_max_length(nums: Vec<i32>) -> i32 {
        let mut first = HashMap::from([(0, -1)]);
        let (mut sum, mut best) = (0, 0);

        for (i, &num) in nums.iter().enumerate() {
            sum += if num == 0 { -1 } else { 1 };

            if let Some(&j) = first.get(&sum) {
                best = best.max(i as i32 - j);
            } else {
                first.insert(sum, i as i32);
            }
        }

        best
    }
}
