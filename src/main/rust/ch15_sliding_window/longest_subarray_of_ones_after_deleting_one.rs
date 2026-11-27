impl Solution {
    /// @param nums binary array
    /// @return     longest subarray of 1s after deleting one element
    pub fn longest_subarray(nums: Vec<i32>) -> i32 {
        let mut zeros = 0;
        let mut start = 0;
        let mut best = 0;

        for (i, &num) in nums.iter().enumerate() {
            zeros += 1 - num;

            while zeros > 1 {
                zeros -= 1 - nums[start];
                start += 1;
            }

            best = best.max((i - start) as i32);
        }

        best
    }
}
