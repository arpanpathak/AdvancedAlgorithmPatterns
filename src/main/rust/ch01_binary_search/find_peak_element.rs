impl Solution {
    /// @param nums the input array (boundaries count as -infinity)
    /// @return     the index of any peak element
    pub fn find_peak_element(nums: Vec<i32>) -> i32 {
        let (mut left, mut right) = (0usize, nums.len().saturating_sub(1));

        while left < right {
            let mid = left + (right - left) / 2;
            if nums[mid] > nums[mid + 1] {
                right = mid;          // falling here -> peak at or left of mid
            } else {
                left = mid + 1;       // rising here -> peak strictly right of mid
            }
        }
        left as i32
    }
}
